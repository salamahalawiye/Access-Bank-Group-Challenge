"""Semantic document retrieval for Member 5."""

from xml.parsers.expat import model

import numpy as np

from sentence_transformers import SentenceTransformer

from document_search import (
    prepare_documents,
    normalize_question
)


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def create_embeddings(documents):
    """Convert document passages into numerical vectors."""

    model = SentenceTransformer(MODEL_NAME)

    texts = [
        document["text"]
        for document in documents
    ]

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    return model, embeddings


def semantic_search(
    question,
    documents,
    model,
    document_embeddings,
    top_k=3
):
    """Find passages with similar meanings."""

    if not question.strip():
        return []

    # expand the question 
    expanded_question = normalize_question(question)

    question_embedding = model.encode(
    [expanded_question],
    normalize_embeddings=True
)[0]

    # Compare question with document embeddings
    scores = np.dot(
        document_embeddings,
        question_embedding
    )

    # Get the highest-scoring passages
    ranked_indices = np.argsort(scores)[::-1][:top_k]

    results = []

    for index in ranked_indices:

        document = documents[index]

        results.append({
            "source": document["source"],
            "question_number": document.get("question_number"),
            "text": document["text"],
            "score": float(scores[index])
        })

    return results


def main():

    print("ACCESS BANK SEMANTIC DOCUMENT SEARCH")

    documents = prepare_documents()

    print("Searchable passages:", len(documents))

    print("Loading embedding model...")

    model, document_embeddings = create_embeddings(documents)

    print("Embedding model ready.")

    while True:

        question = input(
            "\nAsk a question (or type exit): "
        ).strip()

        if question.lower() == "exit":
            print("Goodbye!")
            break

        results = semantic_search(
            question,
            documents,
            model,
            document_embeddings
        )

        if not results:
            print("Please enter a question.")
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