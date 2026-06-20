import streamlit as st
from workflow import process_transcript

# ============ KONFIGURASI ============
st.set_page_config(
    page_title="Customer Interaction Intelligence",
    page_icon="🤖",
    layout="wide"
)

# ============ CSS CUSTOM ============
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    .result-card {
        background: white;
        padding: 15px;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        margin: 5px 0;
        height: 100%;
    }
    
    h1, h2, h3 {
        color: white !important;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 25px !important;
        padding: 10px 30px !important;
        font-weight: bold !important;
    }
    
    .stButton > button:hover {
        transform: scale(1.05);
        box-shadow: 0 5px 20px rgba(0,0,0,0.3);
    }
    
    .footer {
        text-align: center;
        color: rgba(255,255,255,0.7);
        padding: 20px;
        margin-top: 30px;
    }
</style>
""", unsafe_allow_html=True)

# ============ HEADER ============
st.markdown("# 🤖 Customer Interaction Intelligence System")
st.markdown("### Powered by LangChain, LangGraph & LangSmith")
st.markdown("---")

# ============ SIDEBAR ============
with st.sidebar:
    st.markdown("## 📊 Dashboard")
    st.markdown("---")
    st.metric("📝 Total Analisis", "12")
    st.metric("😊 Positif", "7")
    st.metric("😞 Negatif", "3")
    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.markdown("""
    Sistem ini mengotomatiskan analisis percakapan pelanggan.
    
    **Library yang digunakan:**
    - 🧩 LangChain
    - 🎯 LangGraph
    - 📊 LangSmith
    """)

# ============ LAYOUT UTAMA ============

# ROW 1: Input dan Hasil (2 kolom sejajar)
col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("### 📝 Input Transcript")
    transcript = st.text_area(
        "Masukkan percakapan customer:",
        height=250,
        placeholder="Paste transcript di sini..."
    )
    
    if st.button("📂 Load Example"):
        example = """
Customer: Hello, I need help with my billing statement.
Agent: Of course, let me pull up your account.
Customer: I'm seeing a charge of $50 that I don't recognize.
Agent: Let me check that for you.
Customer: Please do it quickly, I'm very dissatisfied!
        """
        st.session_state['example'] = example
        st.rerun()
    
    if 'example' in st.session_state:
        transcript = st.session_state['example']
    
    if st.button("🔍 Analyze", type="primary"):
        if transcript.strip():
            with st.spinner("🔄 Processing transcript..."):
                result = process_transcript(transcript)
            
            if "error" in result:
                st.error(f"❌ {result['error']}")
            else:
                st.session_state['result'] = result
                st.success("✅ Analysis complete!")
        else:
            st.warning("⚠️ Masukkan transcript terlebih dahulu!")

with col2:
    st.markdown("### 📊 Analysis Results")
    
    if 'result' in st.session_state:
        r = st.session_state['result']
        
        # Summary
        st.markdown(f"""
        <div class='result-card'>
            <b>📝 Summary</b><br>
            {r.get('summary', 'N/A')}
        </div>
        """, unsafe_allow_html=True)
        
        # Sentiment
        sentiment = r.get('sentiment', 'neutral')
        score = r.get('sentiment_score', 0)
        
        if sentiment == "positive":
            color = "#4CAF50"
            emoji = "😊"
            label = "POSITIVE"
        elif sentiment == "negative":
            color = "#ff4444"
            emoji = "😞"
            label = "NEGATIVE"
        else:
            color = "#FFA500"
            emoji = "😐"
            label = "NEUTRAL"
        
        st.markdown(f"""
        <div class='result-card' style='border-left: 5px solid {color};'>
            <b>{emoji} Sentiment: {label}</b><br>
            <div style='background: #e0e0e0; border-radius: 10px; height: 20px;'>
                <div style='background: {color}; width: {abs(score)*100}%; height: 20px; border-radius: 10px;'></div>
            </div>
            Score: {score:.2f}
        </div>
        """, unsafe_allow_html=True)

# ============ ROW 2: Topics, Urgency, Confidence ============

if 'result' in st.session_state:
    r = st.session_state['result']
    
    col_a, col_b, col_c = st.columns(3)
    
    with col_a:
        st.markdown(f"""
        <div class='result-card'>
            <b>🏷️ Topics</b><br>
            {', '.join(r.get('topics', [])) or 'No topics'}
        </div>
        """, unsafe_allow_html=True)
    
    with col_b:
        urgency = r.get('urgency', 'low')
        urgen_emoji = "🔴" if urgency == "high" else "🟡" if urgency == "medium" else "🟢"
        st.markdown(f"""
        <div class='result-card'>
            <b>⚡ Urgency</b><br>
            {urgen_emoji} {urgency.upper()}
        </div>
        """, unsafe_allow_html=True)
    
    with col_c:
        st.markdown(f"""
        <div class='result-card'>
            <b>📊 Confidence</b><br>
            {r.get('confidence', 0):.2%}
        </div>
        """, unsafe_allow_html=True)

# ============ ROW 3: Action Items ============

if 'result' in st.session_state:
    r = st.session_state['result']
    
    st.markdown("### ✅ Action Items")
    
    actions = r.get('action_items', [])
    if actions:
        cols = st.columns(len(actions))
        for i, action in enumerate(actions):
            with cols[i]:
                st.markdown(f"""
                <div class='result-card' style='text-align: center;'>
                    📌 {action}
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("No action items identified")

# ============ FOOTER ============
st.markdown("---")
st.markdown("""
<div class='footer'>
    Made with ❤️ for UAS NLP | 2026
</div>
""", unsafe_allow_html=True)