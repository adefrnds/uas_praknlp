"""
LangChain Agents untuk NLP tasks - VERSI TERBARU
"""
# ============ IMPORT UNTUK LANGCHAIN VERSI TERBARU ============
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from typing import List
import os

# ============ LOAD ENV ============
from dotenv import load_dotenv
load_dotenv()

# ============ CEK API KEY ============
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    print("⚠️ OPENAI_API_KEY tidak ditemukan di .env!")
    print("Silakan isi file .env dengan OPENAI_API_KEY=sk-xxx")

# ============ LLM ============
llm = ChatOpenAI(
    model="gpt-3.5-turbo",
    temperature=0.3,
    api_key=api_key
)

# ============ OUTPUT SCHEMA ============
class SentimentAnalysis(BaseModel):
    sentiment: str = Field(description="Sentiment: positive, negative, or neutral")
    sentiment_score: float = Field(description="Score between -1 and 1")
    confidence: float = Field(description="Confidence score between 0 and 1")

class ConversationSummary(BaseModel):
    summary: str = Field(description="Brief summary of the conversation")
    topics: List[str] = Field(description="Main topics discussed")
    key_phrases: List[str] = Field(description="Key phrases from the conversation")

class ActionItems(BaseModel):
    action_items: List[str] = Field(description="Action items identified")
    urgency: str = Field(description="Urgency level: low, medium, or high")

# ============ PARSER ============
sentiment_parser = PydanticOutputParser(pydantic_object=SentimentAnalysis)
summary_parser = PydanticOutputParser(pydantic_object=ConversationSummary)
action_parser = PydanticOutputParser(pydantic_object=ActionItems)

# ============ PROMPT ============
sentiment_prompt = ChatPromptTemplate.from_template("""
Analyze the sentiment of the following customer conversation transcript.

Transcript:
{transcript}

{format_instructions}

Important: Return only valid JSON.
""")

summary_prompt = ChatPromptTemplate.from_template("""
Summarize the following customer conversation and extract key topics.

Transcript:
{transcript}

{format_instructions}

Important: Return only valid JSON.
""")

action_prompt = ChatPromptTemplate.from_template("""
Extract action items and urgency level from the following customer conversation.

Transcript:
{transcript}

{format_instructions}

Important: Return only valid JSON.
""")

# ============ FUNGSI ============
def analyze_sentiment(transcript: str) -> dict:
    """Analisis sentimen dari transcript"""
    try:
        prompt = sentiment_prompt.partial(
            format_instructions=sentiment_parser.get_format_instructions()
        )
        chain = prompt | llm | sentiment_parser
        result = chain.invoke({"transcript": transcript})
        return result.dict()
    except Exception as e:
        print(f"⚠️ Sentiment analysis error: {e}")
        return {
            "sentiment": "neutral",
            "sentiment_score": 0.0,
            "confidence": 0.5
        }

def generate_summary(transcript: str) -> dict:
    """Generate ringkasan dari transcript"""
    try:
        prompt = summary_prompt.partial(
            format_instructions=summary_parser.get_format_instructions()
        )
        chain = prompt | llm | summary_parser
        result = chain.invoke({"transcript": transcript})
        return result.dict()
    except Exception as e:
        print(f"⚠️ Summary generation error: {e}")
        return {
            "summary": "Unable to generate summary.",
            "topics": ["general"],
            "key_phrases": []
        }

def extract_actions(transcript: str) -> dict:
    """Ekstrak action items dari transcript"""
    try:
        prompt = action_prompt.partial(
            format_instructions=action_parser.get_format_instructions()
        )
        chain = prompt | llm | action_parser
        result = chain.invoke({"transcript": transcript})
        return result.dict()
    except Exception as e:
        print(f"⚠️ Action extraction error: {e}")
        return {
            "action_items": ["Follow up with customer"],
            "urgency": "medium"
        }