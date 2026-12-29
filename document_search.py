import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from document_loader import (
    split_loan_guide,
    split_faq
)


def prepare_documents():
    """Prepare both documents for searching."""

    documents = []

    documents.extend(split_loan_guide())
    documents.extend(split_faq())

    return documents


def normalize_question(question):
    """Expand common loan-related expressions."""

    question = question.lower().strip()

    # Recognize different ways of asking about early repayment
    repayment_words = (
        "repay",
        "repayment",
        "pay off",
        "pay back",
        "liquidate"
    )

    has_repayment_word = any(
        word in question
        for word in repayment_words
    )

    has_early_word = "early" in question

    if has_repayment_word and has_early_word:
        question += (
            " liquidate salary advance loan early "
            "pay off loan at convenience"
        )

    return question

def search_documents(question, documents, top_k=3):
    """Retrieve passages relevant to a question."""

    question = normalize_question(question.strip())

    if not question:
        return []

    if not documents:
        return []

    texts = [document["text"] for document in documents]

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    document_vectors = vectorizer.fit_transform(texts)

    question_vector = vectorizer.transform([question])

    scores = cosine_similarity(
        question_vector,
        document_vectors
    )[0]

    ranked_indices = scores.argsort()[::-1][:top_k]

    results = []

    for index in ranked_indices:

        score = float(scores[index])

        if score <= 0:
            continue

        document = documents[index]

        results.append({
            "source": document["source"],
            "text": document["text"],
            "score": score,
            "question_number": document.get("question_number")
        })

    return results


def main():

    documents = prepare_documents()

    print("ACCESS BANK DOCUMENT SEARCH")
    print("Searchable passages:", len(documents))

    while True:

        question = input(
            "\nAsk a question (or type exit): "
        ).strip()

        if question.lower() == "exit":
            print("Goodbye!")
            break

        results = search_documents(question, documents)

        if not results:
            print("No matching passage found.")
            continue

        for result in results:

            print("\n" + "=" * 50)

            print("SOURCE:", result["source"])

            if result["question_number"] is not None:
                print(
                    "FAQ QUESTION:",
                    result["question_number"]
                )

            print(
                "SIMILARITY:",
                round(result["score"], 3)
            )

            print("\nSUPPORTING PASSAGE:")

            print(result["text"])

            print("=" * 50)


if __name__ == "__main__":
    main()