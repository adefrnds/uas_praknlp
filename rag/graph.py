from typing import TypedDict

from langgraph.graph import StateGraph
from langchain_core.runnables import RunnableLambda

from rag.retriever import retriever


class GraphState(TypedDict):
    question: str
    context: str
    answer: str


def retrieve(state):
    docs = retriever.invoke(state["question"])

    context = "\n".join(
        [doc.page_content for doc in docs]
    )

    return {
        "context": context
    }


def generate(state):
    answer = f"""
Pertanyaan:
{state['question']}

Informasi dari dokumen:

{state['context']}
"""

    return {
        "answer": answer
    }


builder = StateGraph(GraphState)

builder.add_node(
    "retrieve",
    RunnableLambda(retrieve)
)

builder.add_node(
    "generate",
    RunnableLambda(generate)
)

builder.set_entry_point("retrieve")

builder.add_edge(
    "retrieve",
    "generate"
)

builder.set_finish_point(
    "generate"
)

graph = builder.compile()