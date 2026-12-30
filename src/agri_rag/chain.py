"""Retrieve, then answer with citations."""
from __future__ import annotations

from dataclasses import dataclass, field

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from .store import VectorStore

NO_ANSWER = (
    "I could not find this in the reports. The corpus covers monthly mandi prices for the "
    "states in the report set between March and May 2019, plus reference notes on how the "
    "prices are recorded. Ask about a commodity, market, month or term that appears there."
)

SYSTEM_PROMPT = """You answer questions about Indian mandi (wholesale market) prices using only the numbered context passages below.

Rules:
- Use only the context. If the answer is not there, say you could not find it in the reports and stop.
- Cite the passage you used for each claim, like [1] or [2][3]. Never cite a passage you did not use.
- Quote numbers exactly as they appear. Do not average, round or convert them unless the question asks.
- Prices are rupees per quintal. Say so when you quote a price.
- Keep the answer to three sentences unless the question asks for a list."""


@dataclass
class Answer:
    text: str
    sources: list[dict] = field(default_factory=list)


def _context_block(hits) -> str:
    blocks = []
    for position, hit in enumerate(hits, start=1):
        meta = hit.document.metadata
        header = f"[{position}] {meta.get('title', meta.get('doc_id'))} - {meta.get('section', '')}"
        blocks.append(f"{header}\n{hit.document.page_content}")
    return "\n\n".join(blocks)


def _sources(hits) -> list[dict]:
    return [
        {
            "rank": position,
            "doc_id": hit.document.metadata.get("doc_id"),
            "title": hit.document.metadata.get("title"),
            "section": hit.document.metadata.get("section"),
            "score": round(hit.score, 4),
        }
        for position, hit in enumerate(hits, start=1)
    ]


def ask(
    question: str,
    store: VectorStore,
    llm=None,
    k: int = 4,
    filters: dict | None = None,
    min_score: float | None = None,
) -> Answer:
    hits = store.search(question, k=k, filters=filters)
    if min_score is not None:
        hits = [hit for hit in hits if hit.score >= min_score]
    if not hits:
        return Answer(text=NO_ANSWER)

    if llm is None:
        # Extractive mode: no model, so return the strongest passages verbatim
        # with their citations. This is what the test suite runs against, and it
        # is the honest fallback when no API key or local model is configured.
        top = hits[:2]
        body = "\n\n".join(
            f"[{position}] {hit.document.metadata.get('title')} - "
            f"{hit.document.metadata.get('section')}\n{hit.document.page_content.strip()}"
            for position, hit in enumerate(top, start=1)
        )
        return Answer(
            text="No language model configured, so here are the closest passages:\n\n" + body,
            sources=_sources(top),
        )

    prompt = ChatPromptTemplate.from_messages(
        [("system", SYSTEM_PROMPT), ("human", "Context:\n{context}\n\nQuestion: {question}")]
    )
    chain = prompt | llm | StrOutputParser()
    text = chain.invoke({"context": _context_block(hits), "question": question})
    return Answer(text=text.strip(), sources=_sources(hits))
