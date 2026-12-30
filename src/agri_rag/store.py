"""A small FAISS-backed vector store with metadata filtering.

Enough for a corpus of a few hundred chunks. A real vector database earns its
place when the corpus grows past a few thousand chunks, when the index has to
be shared between processes, or when metadata filters need to run inside the
search rather than after it. Those limits are written down in the README rather
than hidden.
"""
from __future__ import annotations

import json
import pickle
from dataclasses import dataclass
from pathlib import Path

import faiss
import numpy as np
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings


def _normalise(matrix: np.ndarray) -> np.ndarray:
    faiss.normalize_L2(matrix)
    return matrix


def embedding_text(document: Document) -> str:
    """Text used for the vector, which is not the text shown to the reader.

    Every report has a section called "Largest month-on-month price increases",
    so embedding the section body alone cannot tell April apart from May. The
    title, section and period go into the embedded string; the passage stored
    for the prompt stays clean.
    """
    meta = document.metadata
    header_parts = [meta.get("title", ""), meta.get("section", "")]
    if meta.get("month") and meta.get("year"):
        header_parts.append(f"{meta['month']:02d}/{meta['year']}")
    header = " | ".join(part for part in header_parts if part)
    return f"{header}\n{document.page_content}" if header else document.page_content


@dataclass
class SearchHit:
    document: Document
    score: float


class VectorStore:
    def __init__(self, embeddings: Embeddings, index, documents: list[Document], dim: int):
        self.embeddings = embeddings
        self.index = index
        self.documents = documents
        self.dim = dim

    # ---------------------------------------------------------------- building

    @classmethod
    def build(cls, documents: list[Document], embeddings: Embeddings) -> "VectorStore":
        if not documents:
            raise ValueError("cannot build an index from zero documents")
        vectors = np.array(
            embeddings.embed_documents([embedding_text(d) for d in documents]), dtype="float32"
        )
        _normalise(vectors)
        index = faiss.IndexFlatIP(vectors.shape[1])   # inner product on unit vectors = cosine
        index.add(vectors)
        return cls(embeddings=embeddings, index=index, documents=documents, dim=vectors.shape[1])

    # ----------------------------------------------------------------- search

    def search(
        self,
        query: str,
        k: int = 4,
        filters: dict | None = None,
        oversample: int = 5,
    ) -> list[SearchHit]:
        if not self.documents:
            return []
        vector = np.array([self.embeddings.embed_query(query)], dtype="float32")
        _normalise(vector)
        # metadata filtering happens after the vector search, so pull more
        # candidates than we need before filtering
        fetch = min(len(self.documents), max(k * oversample, k))
        scores, indices = self.index.search(vector, fetch)

        hits: list[SearchHit] = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0:
                continue
            document = self.documents[int(idx)]
            if filters and any(document.metadata.get(key) != value for key, value in filters.items()):
                continue
            hits.append(SearchHit(document=document, score=float(score)))
            if len(hits) == k:
                break
        return hits

    # ------------------------------------------------------------ persistence

    def save(self, directory: Path) -> None:
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, str(directory / "vectors.faiss"))
        with (directory / "documents.pkl").open("wb") as handle:
            pickle.dump(self.documents, handle)
        (directory / "index.json").write_text(
            json.dumps({"count": len(self.documents), "dim": self.dim}, indent=2)
        )

    @classmethod
    def load(cls, directory: Path, embeddings: Embeddings) -> "VectorStore":
        directory = Path(directory)
        index = faiss.read_index(str(directory / "vectors.faiss"))
        with (directory / "documents.pkl").open("rb") as handle:
            documents = pickle.load(handle)
        return cls(embeddings=embeddings, index=index, documents=documents, dim=index.d)
