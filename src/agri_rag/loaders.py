"""Turn the corpus folder into documents with metadata."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

PERIOD_RE = re.compile(r"(20\d{2})-(\d{2})$")


@dataclass
class SourceDoc:
    doc_id: str
    text: str
    metadata: dict = field(default_factory=dict)


def _title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return fallback.replace("-", " ").replace("_", " ").title()


def _period(doc_id: str) -> dict:
    match = PERIOD_RE.search(doc_id)
    if not match:
        return {}
    return {"year": int(match.group(1)), "month": int(match.group(2))}


def load_corpus(root: Path) -> list[SourceDoc]:
    """Read every markdown file under `root`.

    Markdown only, on purpose: the pipeline writes the reports as markdown, so
    the corpus stays diffable and there is no binary blob in the repo. PDF
    loading is available for documents a user drops in (see loaders.load_pdf).
    """
    root = Path(root)
    if not root.exists():
        raise FileNotFoundError(f"corpus directory not found: {root}")
    docs: list[SourceDoc] = []
    for path in sorted(root.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        doc_id = path.stem
        metadata = {
            "doc_id": doc_id,
            "source": str(path.relative_to(root)),
            "kind": path.parent.name,
            "title": _title(text, doc_id),
        }
        metadata.update(_period(doc_id))
        docs.append(SourceDoc(doc_id=doc_id, text=text, metadata=metadata))
    if not docs:
        raise ValueError(f"no markdown files under {root}")
    return docs


def load_pdf(path: Path) -> str:
    """Extract text from a PDF someone drops into the corpus."""
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    return "\n\n".join((page.extract_text() or "") for page in reader.pages)
