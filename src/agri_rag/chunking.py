"""Heading-aware chunking.

Splitting on headings before falling back to a character splitter keeps each
chunk inside one topic and gives every chunk a section label, which is what the
citations in the answer are built from.
"""
from __future__ import annotations

import re

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from .loaders import SourceDoc

HEADING_RE = re.compile(r"^(#{1,3})\s+(.*)$")


def _sections(text: str) -> list[tuple[str, str]]:
    sections: list[tuple[str, str]] = []
    title, buffer = "Introduction", []
    for line in text.splitlines():
        match = HEADING_RE.match(line)
        if match:
            if buffer:
                sections.append((title, "\n".join(buffer).strip()))
            title, buffer = match.group(2).strip(), []
        else:
            buffer.append(line)
    if buffer:
        sections.append((title, "\n".join(buffer).strip()))
    return [(t, b) for t, b in sections if b]


def chunk_document(
    doc: SourceDoc,
    chunk_size: int = 900,
    chunk_overlap: int = 120,
) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", "| ", ". ", " "],
    )
    chunks: list[Document] = []
    for section, body in _sections(doc.text):
        for piece in splitter.split_text(body):
            piece = piece.strip()
            if len(piece) < 40:      # stray table rules and one-word lines
                continue
            metadata = {**doc.metadata, "section": section}
            metadata["chunk_id"] = f"{doc.doc_id}#{len(chunks)}"
            chunks.append(Document(page_content=piece, metadata=metadata))
    return chunks


def chunk_corpus(docs: list[SourceDoc], chunk_size: int = 900, chunk_overlap: int = 120) -> list[Document]:
    out: list[Document] = []
    for doc in docs:
        out.extend(chunk_document(doc, chunk_size=chunk_size, chunk_overlap=chunk_overlap))
    return out
