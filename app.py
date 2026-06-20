import streamlit as st

from rag.graph import graph

st.set_page_config(
    page_title="UAS NLP Chatbot",
    page_icon="🤖"
)

st.title("🤖 UAS NLP Chatbot")

question = st.text_input(
    "Masukkan pertanyaan tentang dokumen PDF:"
)

if st.button("Tanya"):
    result = graph.invoke(
        {
            "question": question
        }
    )

    st.write("### Jawaban")
    st.write(result["answer"])