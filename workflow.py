"""
LangGraph workflow untuk Customer Interaction Intelligence System
"""
from typing import Dict, Any, TypedDict
from langgraph.graph import StateGraph, END
from langgraph.checkpoint import MemorySaver

from agents import analyze_sentiment, generate_summary, extract_actions
from utils import clean_transcript, format_output

# ============ STATE ============
class ConversationState(TypedDict):
    transcript: str
    clean_transcript: str
    sentiment_result: Dict[str, Any]
    summary_result: Dict[str, Any]
    action_result: Dict[str, Any]
    final_output: Dict[str, Any]
    error: str

# ============ FUNGSI NODE ============
def clean_node(state: ConversationState) -> Dict[str, Any]:
    """Membersihkan transcript"""
    try:
        clean_text = clean_transcript(state["transcript"])
        return {"clean_transcript": clean_text}
    except Exception as e:
        return {"error": f"Cleaning failed: {str(e)}"}

def sentiment_node(state: ConversationState) -> Dict[str, Any]:
    """Analisis sentimen"""
    try:
        result = analyze_sentiment(state["clean_transcript"])
        return {"sentiment_result": result}
    except Exception as e:
        return {"error": f"Sentiment analysis failed: {str(e)}"}

def summary_node(state: ConversationState) -> Dict[str, Any]:
    """Generate ringkasan"""
    try:
        result = generate_summary(state["clean_transcript"])
        return {"summary_result": result}
    except Exception as e:
        return {"error": f"Summary generation failed: {str(e)}"}

def action_node(state: ConversationState) -> Dict[str, Any]:
    """Ekstrak action items"""
    try:
        result = extract_actions(state["clean_transcript"])
        return {"action_result": result}
    except Exception as e:
        return {"error": f"Action extraction failed: {str(e)}"}

def aggregate_node(state: ConversationState) -> Dict[str, Any]:
    """Gabungkan semua hasil"""
    try:
        combined = {
            **state["sentiment_result"],
            **state["summary_result"],
            **state["action_result"]
        }
        final = format_output(combined)
        return {"final_output": final}
    except Exception as e:
        return {"error": f"Aggregation failed: {str(e)}"}

# ============ BUAT WORKFLOW ============
def create_workflow():
    """Membuat LangGraph workflow"""
    workflow = StateGraph(ConversationState)
    
    # Tambahkan node-node
    workflow.add_node("clean", clean_node)
    workflow.add_node("sentiment", sentiment_node)
    workflow.add_node("summary", summary_node)
    workflow.add_node("action", action_node)
    workflow.add_node("aggregate", aggregate_node)
    
    # Tentukan alur
    workflow.set_entry_point("clean")
    
    # Setelah clean, jalankan 3 node paralel
    workflow.add_edge("clean", "sentiment")
    workflow.add_edge("clean", "summary")
    workflow.add_edge("clean", "action")
    
    # Setelah selesai, gabungkan
    workflow.add_edge("sentiment", "aggregate")
    workflow.add_edge("summary", "aggregate")
    workflow.add_edge("action", "aggregate")
    
    # Selesai
    workflow.add_edge("aggregate", END)
    
    # Compile dengan memory
    memory = MemorySaver()
    graph = workflow.compile(checkpointer=memory)
    
    return graph

# ============ BUAT GRAPH ============
graph = create_workflow()

# ============ FUNGSI UTAMA ============
def process_transcript(transcript: str) -> Dict[str, Any]:
    """Proses transcript melalui workflow"""
    # Inisialisasi state
    initial_state = ConversationState(
        transcript=transcript,
        clean_transcript="",
        sentiment_result={},
        summary_result={},
        action_result={},
        final_output={},
        error=""
    )
    
    # Jalankan graph
    result = graph.invoke(initial_state)
    
    # Cek error
    if result.get("error"):
        return {"error": result["error"]}
    
    # Return hasil
    return result.get("final_output", {})