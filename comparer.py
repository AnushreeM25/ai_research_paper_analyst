
import glob
import json
import os
import pandas as pd


def format_list_field(value):
    if isinstance(value, list):
        items = [str(x).strip() for x in value if str(x).strip()]
        return "; ".join(items) if items else "Not mentioned"
    if isinstance(value, str) and value.strip():
        return value.strip()
    return "Not mentioned"


def format_text_field(value):
    if isinstance(value, str) and value.strip():
        return value.strip()
    return "Not mentioned"


def load_paper_jsons(folder_path):
    file_paths = sorted(glob.glob(os.path.join(folder_path, "*.json")))
    papers = []

    for path in file_paths:
        with open(path, "r", encoding="utf-8") as f:
            papers.append(json.load(f))

    return papers


def build_comparison_table(papers):
    if not papers:
        return pd.DataFrame()

    table_data = {}
    fields = [
    "Title",
    "Year",
    "PDF File",
    "Methodology",
    "Datasets",
    "Results",
    "Limitations"
]

    for idx, paper in enumerate(papers, start=1):
        table_data[f"Paper {idx}"] = [
    format_text_field(paper.get("title")),
    format_text_field(paper.get("year")),
    format_text_field(paper.get("pdf_filename")),
    format_text_field(paper.get("methodology")),
    format_list_field(paper.get("datasets")),
    format_text_field(paper.get("results")),
    format_list_field(paper.get("limitations"))
    ]

    df = pd.DataFrame(table_data, index=fields)
    df.index.name = "Field"
    return df


def generate_comparison_summary(papers):
    if not papers:
        return "No papers found to summarize."

    lines = ["### 1. Strengths of Each Paper"]

    for i, paper in enumerate(papers, start=1):
        results = format_text_field(paper.get("results"))
        methodology = format_text_field(paper.get("methodology"))

        lines.append(
            f"- **Paper {i}:** Methodology: {methodology[:250]}. "
            f"Results: {results[:250]}."
        )

    lines.append("\n### 2. Key Differences")
    lines.append(
        "- The papers can be compared based on their methodologies, "
        "datasets, and reported results. Refer to the comparison table "
        "for the extracted details."
    )

    lines.append("\n### 3. Common Gaps & Limitations")

    for i, paper in enumerate(papers, start=1):
        limitations = format_list_field(paper.get("limitations"))
        lines.append(f"- **Paper {i}:** {limitations}")

    return "\n".join(lines)


if __name__ == "__main__":
    loaded_papers = load_paper_jsons("integrated_results")

    print("Total papers loaded:", len(loaded_papers))

    table = build_comparison_table(loaded_papers)
    print("\nSIDE-BY-SIDE COMPARISON TABLE:\n")
    print(table.to_string())

    print("\nCOMPARISON SUMMARY:\n")
    print(generate_comparison_summary(loaded_papers))
