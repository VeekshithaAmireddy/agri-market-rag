"""Retrieval evaluation.

Retrieval quality is measured, not assumed. Each question in eval/questions.jsonl
names the documents that can answer it. The eval reports:
  hit@1 / hit@3  - was a correct document in the top 1 or top 3
  MRR            - mean reciprocal rank of the first correct document
  refusal        - share of unanswerable questions whose best score fell below
                   the threshold, so the app says "not in the reports"

This is the number to quote when the corpus, the chunker or the embedding model
changes. It needs no API key and no language model.
"""
from __future__ import annotations

import json
from pathlib import Path

from .store import VectorStore


def load_questions(path: Path) -> list[dict]:
    rows = []
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def evaluate(store: VectorStore, questions: list[dict], k: int = 3, min_score: float = 0.55) -> dict:
    answerable = [q for q in questions if q.get("answerable", True)]
    unanswerable = [q for q in questions if not q.get("answerable", True)]

    hits_at_1 = hits_at_k = 0
    reciprocal_ranks: list[float] = []
    misses: list[dict] = []

    for question in answerable:
        expected = set(question["expected_doc_ids"])
        results = store.search(question["question"], k=k)
        ranked_ids = [hit.document.metadata.get("doc_id") for hit in results]
        rank = next((i + 1 for i, doc_id in enumerate(ranked_ids) if doc_id in expected), None)
        if rank == 1:
            hits_at_1 += 1
        if rank:
            hits_at_k += 1
            reciprocal_ranks.append(1.0 / rank)
        else:
            reciprocal_ranks.append(0.0)
            misses.append({"question": question["question"], "expected": sorted(expected), "got": ranked_ids})

    refused = 0
    false_answers = []
    for question in unanswerable:
        results = store.search(question["question"], k=1)
        best = results[0].score if results else 0.0
        if best < min_score:
            refused += 1
        else:
            false_answers.append({"question": question["question"], "best_score": round(best, 4)})

    n = max(len(answerable), 1)
    return {
        "questions": len(questions),
        "answerable": len(answerable),
        "hit@1": round(hits_at_1 / n, 3),
        "hit@3": round(hits_at_k / n, 3),
        "mrr": round(sum(reciprocal_ranks) / n, 3),
        "refusal_accuracy": round(refused / max(len(unanswerable), 1), 3),
        "unanswerable": len(unanswerable),
        "min_score": min_score,
        "misses": misses,
        "false_answers": false_answers,
    }
