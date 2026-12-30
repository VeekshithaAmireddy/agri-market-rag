"""Command line entry point.

    PYTHONPATH=src python -m agri_rag.cli build-index
    PYTHONPATH=src python -m agri_rag.cli ask "which commodity rose most in April 2019"
    PYTHONPATH=src python -m agri_rag.cli ask "..." --provider ollama
    PYTHONPATH=src python -m agri_rag.cli eval
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .chain import ask as ask_chain
from .chunking import chunk_corpus
from .config import Settings
from .embeddings import FastEmbedEmbeddings
from .evaluate import evaluate, load_questions
from .loaders import load_corpus
from .llm import build_llm
from .store import VectorStore


def _settings(args) -> Settings:
    return Settings(
        corpus_dir=Path(args.corpus),
        index_dir=Path(args.index),
        embed_model=args.embed_model,
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
        top_k=args.top_k,
        min_score=args.min_score,
    )


def cmd_build_index(args) -> int:
    settings = _settings(args)
    docs = load_corpus(settings.corpus_dir)
    chunks = chunk_corpus(docs, settings.chunk_size, settings.chunk_overlap)
    embeddings = FastEmbedEmbeddings(settings.embed_model)
    store = VectorStore.build(chunks, embeddings)
    store.save(settings.index_dir)
    print(f"indexed {len(chunks)} chunks from {len(docs)} documents into {settings.index_dir}/")
    return 0


def cmd_ask(args) -> int:
    settings = _settings(args)
    embeddings = FastEmbedEmbeddings(settings.embed_model)
    store = VectorStore.load(settings.index_dir, embeddings)
    llm = build_llm(args.provider, args.model)
    answer = ask_chain(
        args.question,
        store,
        llm=llm,
        k=settings.top_k,
        min_score=None if args.no_threshold else settings.min_score,
    )
    print(answer.text)
    if answer.sources:
        print("\nSources:")
        for source in answer.sources:
            print(f"  [{source['rank']}] {source['title']} - {source['section']} (score {source['score']})")
    return 0


def cmd_eval(args) -> int:
    settings = _settings(args)
    embeddings = FastEmbedEmbeddings(settings.embed_model)
    store = VectorStore.load(settings.index_dir, embeddings)
    questions = load_questions(Path(args.questions))
    report = evaluate(store, questions, k=args.eval_k, min_score=settings.min_score)
    print(json.dumps(report, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="agri_rag", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    def add_common(subparser):
        """Shared settings, added to each subcommand so they can follow it."""
        subparser.add_argument("--corpus", default="corpus")
        subparser.add_argument("--index", default="index")
        subparser.add_argument("--embed-model", default=Settings.embed_model)
        subparser.add_argument("--chunk-size", type=int, default=Settings.chunk_size)
        subparser.add_argument("--chunk-overlap", type=int, default=Settings.chunk_overlap)
        subparser.add_argument("--top-k", type=int, default=Settings.top_k)
        subparser.add_argument("--min-score", type=float, default=Settings.min_score)
        return subparser

    add_common(sub.add_parser("build-index")).set_defaults(func=cmd_build_index)

    ask_p = add_common(sub.add_parser("ask"))
    ask_p.add_argument("question")
    ask_p.add_argument("--provider", default="none", choices=["none", "ollama", "openai"])
    ask_p.add_argument("--model", default=None)
    ask_p.add_argument("--no-threshold", action="store_true",
                       help="keep passages even when the best match is weak")
    ask_p.set_defaults(func=cmd_ask)

    eval_p = add_common(sub.add_parser("eval"))
    eval_p.add_argument("--questions", default="eval/questions.jsonl")
    eval_p.add_argument("--eval-k", type=int, default=3)
    eval_p.set_defaults(func=cmd_eval)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
