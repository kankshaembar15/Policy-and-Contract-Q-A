# Engineering decisions and justification

## Language: Python 3.11

Python is a good fit because the document processing, embeddings, scientific-computing and prototyping ecosystems are mature. Type hints and dataclasses make the code relatively easy to review. For a lower-memory or more concurrent production service, the retrieval API could be moved to a separately deployed backend.

## Streamlit interface

Streamlit allows a minimal user-facing app with little UI boilerplate, letting this assignment focus on retrieval, citation, validation and code comprehension. It is not a hardened multi-tenant identity or authorization solution. Keep it private or behind authentication for sensitive data.

## PyPDF for ingestion

PyPDF is an all-Python library, avoiding a native executable and preserving page boundaries. It is not OCR and may struggle with scanned pages, tables and complicated columns. `read_document` tracks physical PDF pages starting at 1.

## Overlapping 500-token-ish chunks

`chunk_text` uses **whitespace-delimited words** as a practical approximation of tokens: window 500, overlap 100. This ensures nearby context can appear in adjacent chunks. It is not a true model tokenizer; for exact token budgets, switch to the embedding model tokenizer.

## SentenceTransformers MiniLM

`all-MiniLM-L6-v2` offers efficient and reasonably strong general-purpose local embeddings. Default CPU inference is possible; no hosted LLM API is needed. The first model retrieval typically uses network access, so offline operation requires pre-downloading/caching the model. For domain-specific contracts, compare with legal embedding models using held-out data.

## In-memory numpy cosine retrieval

The demo normalizes embeddings and calculates cosine similarity with matrix multiplication. For a handful of documents, this is simpler to explain and debug than a vector database. As collections grow, add FAISS, hnswlib, or a governed managed store. Avoid serializing untrusted pickle indexes.

## Answer generation: extractive, citation-grounded

The application selects a source sentence with lexical overlap and includes the originating file and page. This limits fabricated text and supports independent checking. Unlike a generative model, it cannot synthesize evidence across clauses; a retrieved sentence can still be incomplete or misleading.

## Conservative refusal

A query needs both adequate semantic similarity and shared substantive keywords. Default threshold: 0.30. This is a **heuristic**, not a calibrated confidence guarantee. Use the 10/5 evaluation, error analysis, and a larger adversarial test set before reporting robust refusal accuracy.

## Alternatives considered

- Hosted LLM API: better paraphrasing, but adds cost, network/privacy dependencies and hallucination risk.
- FAISS/Chroma: useful at scale, unnecessary complexity for tiny demo corpora.
- OCR pipeline: required for scanned PDFs, deliberately omitted to keep ingestion auditable and avoid extra binaries.
- Cross-encoder reranking: may improve relevance, but adds latency; recommended after baseline measurement.
