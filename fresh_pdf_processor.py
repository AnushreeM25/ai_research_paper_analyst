
import os
import re
import tempfile
import pymupdf

from pdf_reader import pdf_to_text
from text_processor import clean_text, make_chunks
from llm_extractor import extract_methodology_and_datasets
from json_builder import build_final_json, validate_json
from prompts_b import extract_results_and_limitations


def extract_title_year(pdf_path):
    document = pymupdf.open(pdf_path)

    first_page = document[0].get_text()
    metadata = document.metadata or {}
    document.close()

    lines = [
        line.strip()
        for line in first_page.splitlines()
        if line.strip()
    ]

    # Extract title from the first page, before author details
    title_lines = []

    for line in lines:
        if line.startswith("--- Page"):
            continue

        # Stop when author names with affiliation numbers appear
        if re.match(
            r"^[A-Z][a-zA-Z'-]+(?:\s+[A-Z][a-zA-Z'-]+){1,4}\s*\d",
            line
        ):
            break

        if "@" in line or "arxiv:" in line.lower():
            break

        title_lines.append(line)

    title = " ".join(title_lines).strip()
    title = re.sub(r"[⋆*]+$", "", title).strip()

    # Use PDF metadata only if first-page title was not found
    if not title:
        title = (metadata.get("title") or "").strip()

    if not title:
        title = "Title could not be extracted"

    # Extract year from publication/date information
    year = "Not mentioned"

    date_patterns = [
        r"arXiv:\S+.*?\b\d{1,2}\s+[A-Za-z]{3,9}\s+(20\d{2})\b",
        r"(?:published|publication date|received|accepted|submitted)"
        r"[^.\n]{0,80}?\b(20\d{2})\b",
        r"©\s*(20\d{2})",
        r"\b(20\d{2})\s+(?:IEEE|ACM|Springer|Elsevier)\b"
    ]

    for pattern in date_patterns:
        match = re.search(
            pattern,
            first_page,
            re.IGNORECASE
        )

        if match:
            year = match.group(1)
            break

    return title, year


def process_uploaded_pdfs(uploaded_files, progress_callback=None):

    if not uploaded_files:
        raise ValueError("Please upload at least one PDF.")

    if len(uploaded_files) > 5:
        raise ValueError("Maximum upload limit is 5 PDFs.")

    processed_papers = []

    for index, uploaded_file in enumerate(uploaded_files, start=1):

        if progress_callback:
            progress_callback(
                f"Processing Paper {index} of {len(uploaded_files)}: "
                f"{uploaded_file.name}"
            )

        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".pdf"
            ) as temp_file:

                temp_file.write(uploaded_file.getvalue())
                temp_path = temp_file.name

            title, year = extract_title_year(temp_path)

            paper_text = pdf_to_text(temp_path)

            if not paper_text.strip():
                raise ValueError(
                    f"No readable text in {uploaded_file.name}"
                )

            cleaned_text = clean_text(paper_text)
            chunks = make_chunks(cleaned_text)

            if not chunks:
                raise ValueError("No text chunks created.")

            # Person A: Methodology and Datasets
            person_a_data = extract_methodology_and_datasets(chunks)

            paper_data = build_final_json(
                person_a_data,
                title,
                year
            )

            # Person B: Results and Limitations
            person_b_data = extract_results_and_limitations(
                cleaned_text
            )

            paper_data["results"] = person_b_data.get(
                "results", "Not mentioned"
            )

            paper_data["limitations"] = person_b_data.get(
                "limitations", ["Not mentioned"]
            )

            # Keep original PDF filename as a separate field
            paper_data["pdf_filename"] = uploaded_file.name

            if not validate_json(paper_data):
                raise ValueError("JSON validation failed.")

            processed_papers.append(paper_data)

            print(
                f"Completed Paper {index}: "
                f"{title} ({year})"
            )

        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)

    return processed_papers
