from pathlib import Path
from pypdf import PdfReader
import re


# Locate our project and documents
BASE_DIR = Path(__file__).resolve().parent
DOCS_DIR = BASE_DIR / "docs"


def load_loan_guide():
    """Read the loan guide."""

    file_path = DOCS_DIR / "loan_guide.txt"

    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()


def split_loan_guide():
    """Split the guide into sections G1 to G12."""

    text = load_loan_guide()

    sections = re.split(r"(?=\[G\d+\])", text)

    documents = []

    for section in sections:
        section = section.strip()

        if not section:
            continue

        match = re.match(r"\[(G\d+)\]", section)

        if match:
            documents.append({
                "source": f"[{match.group(1)}]",
                "text": section,
                "document": "loan_guide.txt"
            })

    return documents


def load_salary_advance_faq():
    """Read the FAQ PDF page by page."""

    file_path = DOCS_DIR / "Salary-Advance-FAQs.pdf"

    reader = PdfReader(file_path)

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text() or ""

        pages.append({
            "page": page_number,
            "text": text
        })

    return pages


def split_faq():
    """Split FAQ pages into smaller searchable passages."""

    pages = load_salary_advance_faq()

    documents = []

    # Match numbered FAQ questions at the beginning of lines
    question_pattern = re.compile(
        r"(?m)^\s*(\d{1,2})\.\s+(?=[A-Za-z])"
    )

    for page in pages:

        page_number = page["page"]
        text = page["text"]

        matches = list(question_pattern.finditer(text))

        # Keep a complete page when no question headings exist
        if not matches:
            documents.append({
                "source": f"[FAQ p. {page_number}]",
                "text": text,
                "document": "Salary-Advance-FAQs.pdf"
            })
            continue

        # Preserve any introductory text before the first question
        introduction = text[:matches[0].start()].strip()

        if introduction:
            documents.append({
                "source": f"[FAQ p. {page_number}]",
                "text": introduction,
                "document": "Salary-Advance-FAQs.pdf"
            })

        # Extract individual questions and their answers
        for index, match in enumerate(matches):

            start = match.start()

            if index + 1 < len(matches):
                end = matches[index + 1].start()
            else:
                end = len(text)

            passage = text[start:end].strip()

            documents.append({
                "source": f"[FAQ p. {page_number}]",
                "question_number": int(match.group(1)),
                "text": passage,
                "document": "Salary-Advance-FAQs.pdf"
            })

    return documents


def main():

    guide_sections = split_loan_guide()
    faq_pages = load_salary_advance_faq()
    faq_passages = split_faq()

    print("DOCUMENT LOADING RESULTS")

    print("Guide sections:", len(guide_sections))
    print("FAQ pages:", len(faq_pages))
    print("FAQ searchable passages:", len(faq_passages))

    print("\nFAQ QUESTION LOCATIONS")

    for passage in faq_passages:

        if "question_number" in passage:

            print(
                f"Question {passage['question_number']}: "
                f"{passage['source']}"
            )


if __name__ == "__main__":
    main()