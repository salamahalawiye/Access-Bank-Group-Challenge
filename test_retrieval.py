"""Tests for Member 5 document retrieval."""

from document_search import (
    prepare_documents,
    search_documents
)


def test_document_count():
    documents = prepare_documents()

    guide = [
        d for d in documents
        if d["source"].startswith("[G")
    ]

    faq = [
        d for d in documents
        if d["source"].startswith("[FAQ")
    ]

    assert len(guide) == 12
    assert len(faq) >= 4

    print("PASS: Both documents indexed")


def test_class_meaning():
    documents = prepare_documents()

    results = search_documents(
        "What does class 1 mean?",
        documents
    )

    assert results
    assert results[0]["source"] == "[G4]"
    assert "higher risk" in results[0]["text"].lower()

    print("PASS: G4 citation supports class meaning")


def test_early_repayment():
    documents = prepare_documents()

    results = search_documents(
        "Can I repay Salary Advance early?",
        documents
    )

    assert results

    top = results[0]

    assert top["source"] == "[FAQ p. 2]"
    assert top["question_number"] == 13
    assert "pay off" in top["text"].lower()

    print("PASS: FAQ question 13 supports early repayment")


def main():

    test_document_count()
    test_class_meaning()
    test_early_repayment()

    print("\nALL RETRIEVAL TESTS PASSED")


if __name__ == "__main__":
    main()