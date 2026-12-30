"""Optional Streamlit front end.

    pip install -r requirements-app.txt
    PYTHONPATH=src streamlit run app.py
"""
from __future__ import annotations

import streamlit as st

from agri_rag.chain import ask
from agri_rag.config import Settings
from agri_rag.embeddings import FastEmbedEmbeddings
from agri_rag.llm import build_llm
from agri_rag.store import VectorStore

st.set_page_config(page_title="Mandi price reports - ask", page_icon="🌾")
st.title("Ask the mandi price reports")

settings = Settings()


@st.cache_resource
def load_store() -> VectorStore:
    return VectorStore.load(settings.index_dir, FastEmbedEmbeddings(settings.embed_model))


provider = st.sidebar.selectbox("Answer with", ["none (passages only)", "ollama", "openai"])
provider_key = provider.split(" ")[0]

try:
    store = load_store()
except Exception as exc:  # noqa: BLE001 - the message is the point
    st.error(f"Index not found. Run `python -m agri_rag.cli build-index` first.\n\n{exc}")
    st.stop()

question = st.text_input("Question", placeholder="Which commodity had the widest spread in Kerala in April 2019?")
if question:
    with st.spinner("Searching"):
        answer = ask(question, store, llm=build_llm(provider_key), k=settings.top_k, min_score=settings.min_score)
    st.markdown(answer.text)
    if answer.sources:
        st.subheader("Sources")
        for source in answer.sources:
            st.write(f"[{source['rank']}] {source['title']} - {source['section']} (score {source['score']})")

st.caption(
    "Built from Agmarknet daily mandi price data (Government of India, NDSAP licence). "
    "The corpus covers March to May 2019."
)
