"""Streamlit UI for local, citation-grounded document Q&A."""
from __future__ import annotations

import os
from pathlib import Path

import streamlit as st

from rag import ABSTAIN, build_rag

ROOT = Path(__file__).resolve().parent
DOCUMENTS = ROOT / "data" / "sample_docs"

st.set_page_config(page_title="Policy & Contract Q&A", page_icon="📄", layout="centered")
st.title("📄 Policy & Contract Q&A")
st.caption("Local embeddings • citations • conservative out-of-scope refusal")

@st.cache_resource(show_spinner="Indexing local documents...")
def index_documents(folder: str, model: str, threshold: float):
    return build_rag(folder, model_name=model, threshold=threshold)

model_name = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
threshold = float(os.getenv("MIN_SIMILARITY", "0.30"))

with st.sidebar:
    st.header("Document collection")
    st.write("Place PDF, TXT or MD files in data/sample_docs, then clear the cache.")
    st.write("No uploaded document is sent to a hosted model.")
    if st.button("Rebuild index"):
        st.cache_resource.clear()
        st.rerun()

try:
    rag = index_documents(str(DOCUMENTS), model_name, threshold)
except (OSError, ValueError, ImportError, RuntimeError) as exc:
    st.error("Unable to index documents. Check dependencies and sample_docs folder.")
    st.exception(exc)
    st.stop()

st.write(f"Indexed **{len(rag.chunks)}** citation-aware chunks.")
question = st.text_input("Ask a question about the documents")
if st.button("Ask", type="primary"):
    if not question.strip():
        st.warning("Enter a question.")
    else:
        result = rag.answer(question.strip())
        st.subheader("Answer")
        st.write(result.text)
        if result.abstained:
            st.info(f"The evidence threshold was not met: {ABSTAIN}")
        else:
            with st.expander("Retrieved evidence and similarity"):
                for hit in result.evidence:
                    st.markdown(f"**{hit.chunk.citation}** · similarity {hit.score:.3f}")
                    st.write(hit.chunk.text[:1800])
