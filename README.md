

\# AI Research Paper Analyst



An AI-powered Python application that analyses and compares multiple research papers using the Google Gemini API.



\## Project Overview



AI Research Paper Analyst helps users analyse 2–5 research paper PDF documents by extracting important information and presenting it in a structured comparison.



\## Features



\- Upload multiple research paper PDFs.

\- Extract text using PyMuPDF.

\- Clean and preprocess extracted text.

\- Extract methodology and datasets using Google Gemini API.

\- Identify research results and limitations.

\- Integrate extracted information using JSON.

\- Compare research papers side by side.

\- Generate comparison summaries.

\- Download reports in CSV, TXT and PDF formats.



\## Technologies Used



\- Python

\- Streamlit

\- Google Gemini API

\- PyMuPDF

\- Pandas

\- ReportLab

\- JSON



\## Project Structure



\- `app.py` – Main Streamlit application.

\- `pdf\_reader.py` – PDF text extraction.

\- `text\_processor.py` – Text cleaning and chunking.

\- `llm\_extractor.py` – AI-based information extraction.

\- `json\_builder.py` – Structured JSON generation.

\- `prompts\_b.py` – Results and limitations extraction.

\- `integrate\_results.py` – Integration of extracted information.

\- `comparer.py` – Research paper comparison.

\- `pdf\_report.py` – PDF report generation.

\- `fresh\_pdf\_processor.py` – Processing newly uploaded PDFs.

\- `requirements.txt` – Project dependencies.



\## Installation



1\. Clone the repository.

2\. Install the required dependencies:



&#x20;  `pip install -r requirements.txt`



3\. Create a `.env` file in the project folder and configure your Gemini API key:



&#x20;  `GEMINI\_API\_KEY=your\_api\_key\_here`



4\. Run the application:



&#x20;  `streamlit run app.py`



\## Output



The application provides a structured comparison of research papers along with downloadable CSV, TXT and PDF reports.



