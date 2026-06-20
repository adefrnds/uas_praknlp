"""
Utility functions untuk Customer Interaction Intelligence System
"""
import json
import re
from typing import Dict, List, Any
from datetime import datetime

def clean_transcript(text: str) -> str:
    """Membersihkan transcript dari noise"""
    # Hapus timestamp seperti [00:00:00]
    text = re.sub(r'\[\d{2}:\d{2}:\d{2}\]', '', text)
    
    # Hapus multiple spaces
    text = re.sub(r'\s+', ' ', text)
    
    # Hapus karakter aneh tapi pertahankan tanda baca dasar
    text = re.sub(r'[^\w\s.,!?]', '', text)
    
    return text.strip()

def save_results(results: Dict[str, Any], filename: str = "analysis_results.json"):
    """Simpan hasil ke file JSON"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

def load_transcripts(filepath: str) -> List[Dict[str, str]]:
    """Load transcripts dari file JSON"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data.get('transcripts', [])
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        return []

def format_output(analysis: Dict[str, Any]) -> Dict[str, Any]:
    """Format output final"""
    return {
        "timestamp": datetime.now().isoformat(),
        "summary": analysis.get("summary", ""),
        "sentiment": analysis.get("sentiment", "neutral"),
        "sentiment_score": analysis.get("sentiment_score", 0),
        "topics": analysis.get("topics", []),
        "action_items": analysis.get("action_items", []),
        "urgency": analysis.get("urgency", "low"),
        "key_phrases": analysis.get("key_phrases", []),
        "confidence": analysis.get("confidence", 0)
    }

def create_sample_data():
    """Membuat sample data untuk testing"""
    import os
    
    sample_data = {
        "transcripts": [
            {
                "id": 1,
                "transcript": """
Customer: Hello, I need help with my billing statement.
Agent: Of course, let me pull up your account.
Customer: I'm seeing a charge of $50 that I don't recognize.
Agent: Let me check that for you.
Customer: Please do it quickly, I'm very dissatisfied!
                """
            },
            {
                "id": 2,
                "transcript": """
Customer: I love your product! It's amazing.
Agent: Thank you! We're glad you like it.
Customer: I will definitely recommend to others.
Agent: We appreciate your support!
                """
            }
        ]
    }
    
    # Buat folder test_data
    os.makedirs("test_data", exist_ok=True)
    
    # Simpan ke file
    with open("test_data/sample_transcripts.json", "w", encoding='utf-8') as f:
        json.dump(sample_data, f, indent=2, ensure_ascii=False)
    
    print("✅ Sample data created in test_data/sample_transcripts.json")