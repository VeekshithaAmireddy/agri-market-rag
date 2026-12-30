import math
import re

import pytest
from langchain_core.embeddings import Embeddings


class HashingEmbeddings(Embeddings):
    """Deterministic bag-of-words embedding, so tests never download a model."""

    def __init__(self, dim: int = 64):
        self.dim = dim

    def _vector(self, text: str) -> list[float]:
        vector = [0.0] * self.dim
        for token in re.findall(r"[a-z0-9]+", text.lower()):
            vector[hash(token) % self.dim] += 1.0
        norm = math.sqrt(sum(v * v for v in vector)) or 1.0
        return [v / norm for v in vector]

    def embed_documents(self, texts):
        return [self._vector(t) for t in texts]

    def embed_query(self, text):
        return self._vector(text)


@pytest.fixture
def embeddings():
    return HashingEmbeddings()
