"""Local, citation-grounded retrieval-augmented QA for policy and contract files."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np

ABSTAIN = "Not found in document."
EXTENSIONS = {".pdf", ".txt", ".md"}
STOPWORDS = frozenset(
    "a an the and or of in on to for by with is are was were be been being "
    "does do did can could should would what which who when where how why "
    "from this that these those it its as at about under into your my their "
    "our please tell me explain specify".split()
)


@dataclass(frozen=True)
class Chunk:
    source: str
    page: int
    index: int
    text: str

    @property
    def citation(self) -> str:
        return f"[{self.source}, p. {self.page}]"


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float


@dataclass(frozen=True)
class Answer:
    text: str
    citations: tuple[str, ...]
    evidence: tuple[Hit, ...]
    abstained: bool


def keywords(text: str) -> set[str]:
    return {
        word for word in re.findall(r"[a-z0-9]+", text.lower())
        if len(word) > 2 and word not in STOPWORDS
    }


def chunk_text(
    text: str, source: str, page: int, size: int = 500, overlap: int = 100
) -> list[Chunk]:
    """Make approximately 500 whitespace-token chunks without crossing page boundaries."""
    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("Require 0 <= overlap < size.")
    words = text.split()
    output = []
    step = size - overlap
    for start in range(0, len(words), step):
        segment = words[start:start + size]
        if not segment:
            break
        output.append(Chunk(source, page, len(output), " ".join(segment)))
        if start + size >= len(words):
            break
    return output


def read_document(path: Path) -> list[tuple[int, str]]:
    """Return (1-indexed page, text) pairs. PDFs retain actual page numbers."""
    suffix = path.suffix.lower()
    if suffix not in EXTENSIONS:
        raise ValueError(f"Unsupported format: {suffix}")
    if suffix == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        if reader.is_encrypted:
            raise ValueError("Encrypted PDFs are not supported.")
        return [
            (number, page.extract_text() or "")
            for number, page in enumerate(reader.pages, start=1)
        ]
    return [(1, path.read_text(encoding="utf-8"))]


def discover_documents(folder: Path, max_bytes: int = 15_000_000) -> list[Path]:
    """Only ingest regular files directly under the explicitly selected folder."""
    root = folder.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Document path must be a directory.")
    selected = []
    for path in sorted(root.iterdir()):
        if path.is_symlink() or not path.is_file() or path.suffix.lower() not in EXTENSIONS:
            continue
        if path.stat().st_size > max_bytes:
            raise ValueError(f"File exceeds size limit: {path.name}")
        selected.append(path)
    return selected


def load_chunks(folder: Path, size: int = 500, overlap: int = 100) -> list[Chunk]:
    chunks = []
    for path in discover_documents(folder):
        for page_number, page_text in read_document(path):
            if page_text.strip():
                chunks.extend(chunk_text(page_text, path.name, page_number, size, overlap))
    return chunks


class SentenceTransformerEncoder:
    """On-device embeddings. Initial model download requires internet; later runs are local."""

    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(model_name)

    def encode(self, texts: list[str]) -> np.ndarray:
        vectors = self.model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)
        return np.asarray(vectors, dtype=np.float32)


class LocalRAG:
    def __init__(
        self,
        chunks: Iterable[Chunk],
        encoder=None,
        top_k: int = 3,
        min_similarity: float = 0.30,
    ):
        self.chunks = list(chunks)
        self.encoder = encoder if encoder is not None else SentenceTransformerEncoder()
        self.top_k = top_k
        self.min_similarity = min_similarity
        self.vectors = (
            self._normalize(self.encoder.encode([chunk.text for chunk in self.chunks]))
            if self.chunks else np.empty((0, 0), dtype=np.float32)
        )

    @staticmethod
    def _normalize(vectors: np.ndarray) -> np.ndarray:
        vectors = np.asarray(vectors, dtype=np.float32)
        if vectors.ndim == 1:
            vectors = vectors.reshape(1, -1)
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        return vectors / np.maximum(norms, 1e-12)

    def retrieve(self, question: str) -> list[Hit]:
        if not self.chunks or not question.strip():
            return []
        query = self._normalize(self.encoder.encode([question]))[0]
        scores = self.vectors @ query
        indices = np.argsort(-scores)[:self.top_k]
        return [Hit(self.chunks[int(idx)], float(scores[idx])) for idx in indices]

    @staticmethod
    def _candidate_sentences(text: str) -> list[str]:
        # Split on sentence punctuation, preserving short numbered clauses.
        return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]

    def answer(self, question: str) -> Answer:
        """Conservative extractive generation: every returned sentence is source text."""
        hits = self.retrieve(question)
        query_terms = keywords(question)
        if not query_terms:
            return Answer(ABSTAIN, (), (), True)

        accepted = []
        for hit in hits:
            if hit.score < self.min_similarity:
                continue
            # Similarity alone can retrieve unrelated contractual boilerplate.
            if not (keywords(hit.chunk.text) & query_terms):
                continue
            accepted.append(hit)
        if not accepted:
            return Answer(ABSTAIN, (), tuple(hits), True)

        candidates = []
        for hit in accepted:
            for sentence in self._candidate_sentences(hit.chunk.text):
                overlap_count = len(keywords(sentence) & query_terms)
                if overlap_count:
                    candidates.append(
                        (overlap_count / max(1, len(query_terms)), hit.score, sentence, hit)
                    )
        if not candidates:
            return Answer(ABSTAIN, (), tuple(hits), True)

        candidates.sort(key=lambda item: (-item[0], -item[1]))
        # Keep a focused, auditable answer rather than concatenating unrelated passages.
        _, _, sentence, best = candidates[0]
        citation = best.chunk.citation
        return Answer(f"{sentence} {citation}", (citation,), tuple(accepted), False)


def build_rag(
    folder: str | Path,
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
    threshold: float = 0.30,
) -> LocalRAG:
    return LocalRAG(load_chunks(Path(folder)), SentenceTransformerEncoder(model_name),
                    min_similarity=threshold)
