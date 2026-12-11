# Project submission checklist

| Criterion | Evidence | Current status |
| --- | --- | --- |
| Working code | `rag.py`, `app.py`, `requirements.txt` | Committed; real-environment run still required |
| Public GitHub repository | https://github.com/kankshaembar15/Policy-and-Contract-Q-A | Public repository |
| Stack and Python justification | `ENGINEERING_DECISIONS.md` | Documented |
| Explain ≥50% of AI-assisted code | `AI_CODE_REVIEW.md` | Main methods explained with trade-offs |
| Security: secrets and protected files | `.gitignore`, `.env.example`, `SECURITY.md` | Documented and baseline controls present |
| Secure deployment guidance | `Dockerfile`, `DEPLOYMENT.md` | Baseline documented; not production-hardened |
| Local embeddings | `SentenceTransformerEncoder` | Implemented; first-run model download required |
| Page-specific citations | `Chunk.citation`, `read_document` | Implemented |
| Out-of-scope decline | `ABSTAIN` in `rag.py` | Implemented; threshold not validated on full benchmark |
| 10 answerable + 5 out-of-scope questions | `evaluation/questions.json` | Authored |
| Actual X/Y OOS decline metric | `python evaluate.py` | **Not measured yet** |
| Tests | `tests/` | Authored; run `pytest -q` |
| No secrets or proprietary input | Synthetic `data/sample_docs/` | Sample data only |

## Final commands

1. `pip install -r requirements.txt`
2. `pytest -q`
3. `python evaluate.py`
4. `streamlit run app.py`

Record the actual number of declined out-of-scope questions as **X/5** from the evaluation report. Do not invent results. If X is lower than 5, document false positives, tune using a *development* set, and keep a held-out test set.
