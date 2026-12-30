"""Embeddings through fastembed, wrapped in LangChain's Embeddings interface.

fastembed runs the model through ONNX Runtime, so `pip install` pulls roughly
60 MB instead of the ~2 GB that torch costs. The interface is the same one the
rest of LangChain expects, so swapping in OpenAIEmbeddings or HuggingFaceBgeEmbeddings
is a one-line change.
"""
from __future__ import annotations

from langchain_core.embeddings import Embeddings


class FastEmbedEmbeddings(Embeddings):
    def __init__(
        self,
        model_name: str = "BAAI/bge-small-en-v1.5",
        cache_dir: str | None = None,
        batch_size: int = 16,
    ):
        from fastembed import TextEmbedding

        self.model_name = model_name
        self.batch_size = batch_size
        self.model = TextEmbedding(model_name=model_name, cache_dir=cache_dir)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        # small batches keep peak memory low, which matters on a laptop that is
        # also running the editor and a browser
        return [
            [float(x) for x in vector]
            for vector in self.model.embed(list(texts), batch_size=self.batch_size)
        ]

    def embed_query(self, text: str) -> list[float]:
        # bge models are trained with a query prefix; fastembed applies it here.
        vector = next(iter(self.model.query_embed([text])))
        return [float(x) for x in vector]
