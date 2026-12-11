# Security and privacy

## Assets and threat model

Protect private contracts, policy text, user queries, credentials, cache folders, trained model artifacts and deployment settings. Risks include accidental Git commit of confidential files, malicious document payloads, public app exposure, dependency compromise and unauthorized document access.

## Secrets and protected files

- Never place API keys, tokens, private company policies, SSH keys or passwords in this repository.
- `.gitignore` excludes `.env`, private document folders, virtual environments, database files and key material.
- `.env.example` contains **only nonsensitive template values**. The application reads exported environment variables; it does not automatically parse `.env`.
- Git ignore rules **do not protect already tracked files**. If a secret is committed, revoke/rotate it immediately, remove it from Git history with an approved process, and check downstream mirrors.
- Treat `data/sample_docs/` as **public demo material only**. It contains fictional documents.
- Use a secret store or protected CI environment variables in deployment. Do not print secrets or source text in application logs.

## Files and ingestion

- Default source path is fixed to `data/sample_docs`, not user-controlled request paths.
- Loader accepts only `.pdf`, `.txt`, `.md`, ignores symlinks and limits files to 15 MB each. It does not recursively traverse folders.
- Size limiting is a basic guard; decompression/memory amplification is still possible for malicious PDFs.
- Avoid feeding untrusted PDFs to privileged processes. For a public service, scan and parse in a resource-limited container with storage isolation.
- Documents are **data**, not instructions; do not execute embedded commands, scripts or prompt-like text.

## Embedding model supply chain

The app performs inference locally, but the default SentenceTransformers model may be **downloaded over the network on first use**. Review the model publisher and licenses, prefetch an approved revision, and run `HF_HUB_OFFLINE=1` once cached. The code does not claim that first-time setup is air-gapped.

## Runtime and deployment

- Dockerfile uses a non-root user; do not run privileged or mount host secrets unnecessarily.
- The Streamlit app has **no built-in authentication, tenant isolation, rate limiting or TLS**. Do not publish it with sensitive documents unless an authenticated reverse proxy, HTTPS, network limits and authorization checks are configured.
- Restrict egress after model installation when handling sensitive source materials.
- Scan images and dependencies; pin versions/revisions and generate an SBOM for production.
- Treat cited output as an aid, not binding contract interpretation.

## Vulnerability reporting

Do not post exploits, credentials, proprietary contracts or personal data in public issues. Contact the repository owner privately for security concerns.
