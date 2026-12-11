# Deployment guide

## Local development (recommended for this demo)

1. Install Python 3.11.
2. Run `python -m venv .venv`.
3. Activate the virtual environment.
4. Run `pip install -r requirements.txt`.
5. Keep only fictional documents in `data/sample_docs/` for public demonstrations.
6. Run `pytest -q` and then `python evaluate.py`.
7. Run `streamlit run app.py`, open the displayed local URL.

First-time execution downloads the embedding model; internet is required for that setup unless the approved weights have already been cached.

## Docker

Build from the repo root:

`docker build -t policy-contract-rag:local .`

Run bound to the local machine only:

`docker run --rm -p 127.0.0.1:8501:8501 policy-contract-rag:local`

The image installs Python packages during build. The embedding model may download on first container execution. For a fully offline production artifact, prefetch and package an approved model revision in a build stage, use fixed dependencies and disable outbound traffic.

## Before public deployment

**Do not directly expose this demo with real confidential documents.** Add HTTPS, SSO/authentication, authorization by document, rate limiting, monitoring, input validation and a privacy policy. Enforce small document quotas and memory/CPU/time limits. Scan dependencies, rotate secrets, run as non-root and restrict filesystem mounts. Consider storing user documents outside the public repository.

## Configuration

- `EMBEDDING_MODEL`: approved local embedding model path or model ID.
- `MIN_SIMILARITY`: heuristic retrieval cutoff, default `0.30`.
- `HF_HUB_OFFLINE=1`: avoid online Hugging Face lookup after model files are cached.

Example on macOS/Linux: `MIN_SIMILARITY=0.35 streamlit run app.py`.

Windows PowerShell: `$env:MIN_SIMILARITY="0.35"; streamlit run app.py`.

## Verification

Run `pytest -q` and `python evaluate.py`. Review `evaluation/results.json` for actual counts; do not claim all five out-of-scope questions were successfully declined until you have executed and inspected the full model benchmark. Check retrieved passages manually for semantic correctness.
