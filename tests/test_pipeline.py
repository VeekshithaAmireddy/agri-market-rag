from pathlib import Path

from langchain_core.documents import Document

from agri_rag.chunking import chunk_corpus, chunk_document
from agri_rag.chain import NO_ANSWER, ask
from agri_rag.evaluate import evaluate
from agri_rag.loaders import SourceDoc, load_corpus
from agri_rag.store import VectorStore, embedding_text


def test_loads_corpus_with_metadata():
    docs = load_corpus(Path("corpus"))
    assert len(docs) >= 30
    by_id = {d.doc_id: d for d in docs}
    april = by_id["national_2019-04"]
    assert april.metadata["year"] == 2019
    assert april.metadata["month"] == 4
    assert april.metadata["title"].startswith("All India mandi price report")
    assert by_id["glossary"].metadata["kind"] == "reference"


def test_chunks_carry_the_section_they_came_from():
    doc = SourceDoc(
        doc_id="demo_2019-04",
        text=("# Demo report\n\n## Headline numbers\n\nThis month had twelve records across four markets.\n\n"
              "## Widest spreads\n\nLime traded at a spread far wider than any other commodity.\n"),
        metadata={"doc_id": "demo_2019-04", "title": "Demo report", "year": 2019, "month": 4},
    )
    chunks = chunk_document(doc)
    sections = {c.metadata["section"] for c in chunks}
    assert "Headline numbers" in sections
    assert "Widest spreads" in sections
    assert all(c.metadata["doc_id"] == "demo_2019-04" for c in chunks)


def test_embedding_text_carries_the_period():
    doc = Document(page_content="body", metadata={"title": "All India mandi price report - April 2019",
                                                  "section": "Widest price spreads", "month": 4, "year": 2019})
    text = embedding_text(doc)
    assert "All India mandi price report - April 2019" in text
    assert "04/2019" in text
    assert text.endswith("body")


def test_store_search_and_roundtrip(tmp_path, embeddings):
    docs = [
        Document(page_content="modal price is the most traded price", metadata={"doc_id": "a", "title": "A", "section": "s"}),
        Document(page_content="a quintal is one hundred kilograms", metadata={"doc_id": "b", "title": "B", "section": "s"}),
    ]
    store = VectorStore.build(docs, embeddings)
    hits = store.search("how many kilograms in a quintal", k=1)
    assert hits[0].document.metadata["doc_id"] == "b"

    store.save(tmp_path)
    reloaded = VectorStore.load(tmp_path, embeddings)
    assert len(reloaded.documents) == 2
    assert reloaded.search("modal price", k=1)[0].document.metadata["doc_id"] == "a"


def test_metadata_filter(embeddings):
    docs = [
        Document(page_content="april report spread", metadata={"doc_id": "apr", "month": 4, "title": "t", "section": "s"}),
        Document(page_content="may report spread", metadata={"doc_id": "may", "month": 5, "title": "t", "section": "s"}),
    ]
    store = VectorStore.build(docs, embeddings)
    hits = store.search("report spread", k=1, filters={"month": 5})
    assert hits[0].document.metadata["doc_id"] == "may"


def test_ask_without_a_model_returns_passages_with_sources(embeddings):
    docs = [Document(page_content="The modal price is the most traded price of the day.",
                     metadata={"doc_id": "glossary", "title": "Glossary", "section": "Glossary"})]
    store = VectorStore.build(docs, embeddings)
    answer = ask("what is the modal price", store, llm=None, k=1)
    assert "modal price" in answer.text.lower()
    assert answer.sources[0]["doc_id"] == "glossary"


def test_ask_refuses_when_nothing_clears_the_threshold(embeddings):
    docs = [Document(page_content="unrelated text about something else entirely",
                     metadata={"doc_id": "x", "title": "X", "section": "s"})]
    store = VectorStore.build(docs, embeddings)
    answer = ask("who won the cricket world cup", store, llm=None, k=1, min_score=0.99)
    assert answer.text == NO_ANSWER
    assert answer.sources == []


def test_eval_reports_metrics(embeddings):
    docs = [Document(page_content="a quintal is one hundred kilograms",
                     metadata={"doc_id": "units", "title": "Units", "section": "s"})]
    store = VectorStore.build(docs, embeddings)
    questions = [
        {"question": "how many kilograms in a quintal", "expected_doc_ids": ["units"]},
        {"question": "what is the moon made of", "answerable": False},
    ]
    report = evaluate(store, questions, k=1, min_score=0.9)
    assert report["hit@1"] == 1.0
    assert report["refusal_accuracy"] == 1.0
