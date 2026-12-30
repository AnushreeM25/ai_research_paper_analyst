
import json
import os
import time
import re
from google import genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash-lite"


def generate_with_retry(prompt):
    for attempt in range(4):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=prompt
            )
            return response.text.strip()

        except Exception as e:
            error_text = str(e)

            if "429" not in error_text and "RESOURCE_EXHAUSTED" not in error_text:
                raise

            match = re.search(r"retry in ([0-9.]+)s", error_text, re.I)
            wait_time = float(match.group(1)) + 3 if match else 60

            if attempt == 3:
                raise RuntimeError(
                    f"Gemini quota is still exhausted. "
                    f"Please wait and try again later. Original error: {e}"
                )

            print(f"Gemini rate limit reached. Waiting {wait_time:.0f} seconds...")
            time.sleep(wait_time)


def extract_methodology_and_datasets(chunks):
    all_extractions = []

    for i, chunk in enumerate(chunks, start=1):
        print(f"Analysing chunk {i}/{len(chunks)}...")

        prompt = f"""
You are an academic research paper analysis assistant.

Extract ONLY the research methodology and datasets belonging
to the paper being analysed.

METHODOLOGY:
- Identify the actual method used by the authors.
- Include experiments, models, algorithms, surveys or research design.
- Exclude methods from cited studies.
- If not mentioned, return "Not mentioned".

DATASETS:
- Include only datasets actually used by the authors.
- Do not include datasets from related work.
- If none are mentioned, return [].

Use only supplied text. Never guess.

Return valid JSON only:
{{
    "methodology": "...",
    "datasets": []
}}

Research paper text:
{chunk}
"""

        # Keep requests below the Free Tier limit of 15 per minute.
        if i > 1:
            time.sleep(4.5)

        result_text = generate_with_retry(prompt)
        result_text = result_text.replace("```json", "").replace("```", "").strip()

        extracted_data = json.loads(result_text)
        all_extractions.append(extracted_data)

    return all_extractions
