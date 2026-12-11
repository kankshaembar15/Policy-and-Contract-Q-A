# AI-assisted code review and explanation

This section explains the majority of the meaningful logic in the project so a reviewer can discuss, justify and improve it instead of merely presenting generated code.

## Walkthrough of the implementation

1. **`Chunk` / `Hit` / `Answer` dataclasses:** Structured, immutable records keep source-page metadata tied to retrieved text and make citation tracking explicit.
2. **`keywords`:** Lowercases and extracts alphanumeric terms, removing generic stopwords. Used only as a secondary relevance filter, never as proof of entailment. Limitations: naive stemming, numbers and synonyms.
3. **`chunk_text`:** Uses sliding windows over words; `step = size - overlap`. It retains `source` and `page` and refuses invalid overlap values. Improve by respecting sentences and using a real model tokenizer.
4. **`read_document`:** For PDFs, `PdfReader` extracts per-page text, preserving a 1-based page index. For TXT/MD it uses UTF-8 and one synthetic page. Improve with structured document parsing and table-aware extraction.
5. **`discover_documents`:** Considers direct children of the configured folder, rejects symlinks, filters extensions and caps file size. This reduces accidental reads but is not a sandbox against every filesystem threat. Improve with runtime access controls and path allowlisting.
6. **`load_chunks`:** Combines extraction and page-bound chunking so no chunk spans multiple PDF pages. Improve by reporting unreadable files and detecting missing OCR.
7. **`SentenceTransformerEncoder`:** Loads a local embedding model and returns normalized vectors. Model installation can download weights; after caching, inference is local. Improve with pinned model revision and explicit offline mode.
8. **`LocalRAG.__init__`:** Builds and holds one embedding per document chunk. This trades memory for simple retrieval. Improve with batch processing/persistent indexes for large corpora.
9. **`_normalize`:** Divides vectors by Euclidean norms and guards division by zero. This makes dot products equal cosine similarity on nonzero vectors.
10. **`retrieve`:** Encodes the question, computes similarity against all chunks and sorts the best K. Complexity is linear in corpus size; use approximate nearest neighbor search for scale.
11. **`answer`:** First rejects candidates under the threshold or lacking substantive keyword overlap. Then ranks sentences by token coverage and embedding similarity. It copies a sentence directly and appends a citation. It does not use an LLM or guarantee the returned sentence answers all aspects of a question.
12. **`app.py`:** Uses Streamlit cache to prevent repeated indexing per interaction and displays retrieval evidence. Improve with per-user authorization, file validation and cache eviction.
13. **`evaluate.py`:** Reads a fixed question set, runs the actual RAG and records scope accuracy plus citation formatting. Do not mistake citation formatting for proof of factual grounding.
14. **`tests/`:** Injects a fake encoder so core logic can be tested deterministically, without internet or heavyweight models.

## Risks and concrete improvements

- **Semantic false positives:** add an evidence-entailment classifier and benchmark hard negatives.
- **Semantic false negatives:** calibrate similarity and improve query rewriting on a larger labeled test set.
- **Phrase-level errors:** choose complete clauses; evaluate exact factual correctness against reference answers.
- **PDF layout issues:** test tables and multi-column policies; add OCR in a separate, isolated step if needed.
- **Model supply chain:** pin exact dependency versions, hashes and model revision; scan dependencies regularly.
- **Privacy:** prohibit public uploads of confidential contracts; authenticate access and isolate tenants.
- **Reproducibility:** record model revision, package lock and benchmark runtime/hardware.
- **Evaluation leakage:** maintain separate development and held-out evaluation sets.

## What I would change first

I would add reference-answer grading, stronger negative examples, and an entailment-aware verifier. I would next add repeatable CI, strict dependency locking, and authenticated document storage. These changes target the largest gaps between a working classroom demo and a safe production application.
