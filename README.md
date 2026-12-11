# Policy & Contract Q&A — Local Citation-Grounded RAG

A small, auditable Retrieval-Augmented Generation (RAG) system for answering questions about PDF, TXT and Markdown policies or contracts. It runs embedding inference locally and returns **verbatim source sentences with file and page citations**, rather than inventing legal or policy facts. Out-of-scope questions are declined with the exact text **Not found in document.**

> This repository was reconstructed from project requirements. The included contracts and policies are synthetic examples, not legal advice or real organizational policies. It has not been independently production-certified.

## Quick start

Python 3.11 recommended.

1. Clone this repository.
2. Create a virtual environment: `python -m venv .venv`.
3. Activate it on Windows: `.venv\Scripts\activate` (macOS/Linux: `source .venv/bin/activate`).
4. Install dependencies: `pip install -r requirements.txt`.
5. Start the interface: `streamlit run app.py`.

On the first run, the sentence-transformers embedding model downloads from Hugging Face. Subsequent inference occurs locally. The app does **not** call a remote LLM API.

Put your own **non-sensitive** files inside `data/sample_docs/` and click **Rebuild index**. Supported formats: `.pdf`, `.txt`, `.md`. Text-based PDFs work; scanned PDFs require a separate OCR pipeline.

## Data flow

`PDF / TXT / MD → page-aware extraction → overlapping ~500-word chunks → local MiniLM embeddings → cosine similarity → lexical relevance gate → extractive sentence answer + citation`

Citation example: `Employees receive 18 annual leave days. [example_policy.txt, p. 1]`

**Boundary:** This is a conservative *extractive* RAG implementation, not a generative LLM. Returning only source text makes answers easier to audit, but does not guarantee semantic correctness, multi-hop reasoning, or perfect out-of-scope detection.

## Evaluate

Run unit tests without downloading the model (numpy and pytest still required):

`pytest -q`

Run the complete 15-question evaluation after installing dependencies and downloading the model:

`python evaluate.py --docs data/sample_docs --questions evaluation/questions.json --report evaluation/results.json`

The benchmark contains **10 in-scope and 5 out-of-scope** questions. The report records:
- exact number declined: `declined_out_of_scope / total_out_of_scope`
- number of in-scope questions answered
- scope-classification rate
- citation-format coverage
- per-question predictions

Do not report a success rate until you have executed `evaluate.py` on the target environment. A citation-format check alone does not verify that an answer is factually relevant.

## Architecture and configuration

- `rag.py`: extraction, chunking, local embeddings, retrieval and refusal.
- `app.py`: Streamlit interface and caching.
- `evaluate.py` + `evaluation/questions.json`: benchmark and metrics.
- `tests/`: deterministic tests using a fake embedding encoder.
- `data/sample_docs/`: safe fictional reference documents.
- `ENGINEERING_DECISIONS.md`: technology and design choices.
- `AI_CODE_REVIEW.md`: code explanation, limitations and improvements.
- `SECURITY.md` and `DEPLOYMENT.md`: privacy and deployment guidance.

Environment options: `EMBEDDING_MODEL` (model name; defaults to `sentence-transformers/all-MiniLM-L6-v2`) and `MIN_SIMILARITY` (defaults to `0.30`). See `.env.example`. The application does not automatically load `.env`; supply environment variables through your shell or runtime. Never commit credentials or private documents.

## Known limitations

Semantic similarity plus token overlap is an imperfect out-of-scope detector. It may answer a question from a tangentially related sentence, or decline valid paraphrases. The model is trained for general semantic similarity, not legal entailment. Clause extraction does not split tables accurately; multi-column/scanned PDFs may lose reading order. The demo keeps vectors in RAM and re-indexes on restart; no persistent vector store or authentication is provided.

See `SUBMISSION_CHECKLIST.md` before claiming full completion of the evaluation rubric.
