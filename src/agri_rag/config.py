"""Defaults shared by the CLI and the Streamlit app."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

# bge-small is a 384-dimension English retrieval model: good quality, about 90 MB,
# and fastembed runs it through ONNX so there is no torch install.
DEFAULT_EMBED_MODEL = "BAAI/bge-small-en-v1.5"

# Below this cosine similarity the app refuses instead of answering from a
# passage that is only loosely related. Calibrated with `cli eval`.
DEFAULT_MIN_SCORE = 0.65


@dataclass
class Settings:
    corpus_dir: Path = Path("corpus")
    index_dir: Path = Path("index")
    embed_model: str = DEFAULT_EMBED_MODEL
    chunk_size: int = 900
    chunk_overlap: int = 120
    top_k: int = 4
    min_score: float = DEFAULT_MIN_SCORE
