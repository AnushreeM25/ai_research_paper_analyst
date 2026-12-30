import json
import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load secret API key from the .env file
load_dotenv()

# Put the fastest free model first, with backups if one is busy
FREE_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.6-flash",
    "gemini-4-hydrogen",
    "gemini-3.8-flash",
]


def get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "paste_your_actual_key_here":
        raise ValueError("GEMINI_API_KEY is missing in your .env file.")
    # Wait up to 60 seconds (60,000 milliseconds) per attempt
    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=60_000),
    )




def call_gemini(prompt: str, json_mode: bool = True) -> str:
    """Calls Gemini with retries for temporary server and rate-limit errors."""

    import re
    import time

    client = get_gemini_client()

    config_kwargs = {"temperature": 0.1}

    if json_mode:
        config_kwargs["response_mime_type"] = "application/json"

    for attempt in range(5):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config=types.GenerateContentConfig(**config_kwargs),
            )

            return response.text.strip()

        except Exception as err:
            error_text = str(err)

            is_rate_limit = (
                "429" in error_text or
                "RESOURCE_EXHAUSTED" in error_text
            )

            is_server_busy = (
                "503" in error_text or
                "UNAVAILABLE" in error_text
            )

            if not is_rate_limit and not is_server_busy:
                raise

            if attempt == 4:
                raise RuntimeError(
                    f"Gemini is still unavailable after retries: {err}"
                )

            match = re.search(
                r"retry in ([0-9.]+)s",
                error_text,
                re.IGNORECASE
            )

            if match:
                wait_time = float(match.group(1)) + 3
            elif is_server_busy:
                wait_time = 15 * (attempt + 1)
            else:
                wait_time = 60

            print(
                f"Gemini temporarily unavailable. "
                f"Retrying in {wait_time:.0f} seconds..."
            )

            time.sleep(wait_time)

    raise RuntimeError("Gemini request failed.")



def extract_results_and_limitations(paper_text: str) -> dict:
    """Uses Gemini to extract ONLY 'results' and 'limitations' from paper text."""
    prompt = f"""
You are an AI research assistant. Read the research paper text below and extract ONLY two things:
1. "results": A short summary of the main findings, accuracy, or performance metrics written in the text.
2. "limitations": A list of drawbacks, weaknesses, or gaps written by the authors (check Discussion, Limitations, or Future Work sections too).

STRICT RULES:
- Use ONLY facts explicitly written in the text below. Do NOT guess or invent anything.
- If results are missing from the text, set "results" to "Not mentioned".
- If limitations are missing from the text, set "limitations" to ["Not mentioned"].
- Return ONLY valid JSON in this exact format:
{{
  "results": "...",
  "limitations": ["...", "..."]
}}

PAPER TEXT:
{paper_text}
"""

    raw_text = call_gemini(prompt, json_mode=True)

    # Clean up ```json wrappers if the model adds them
    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`")
        if raw_text.startswith("json"):
            raw_text = raw_text[4:].strip()

    data = json.loads(raw_text)

    # Make sure both fields always match the team's shared JSON format
    results = data.get("results", "Not mentioned")
    if isinstance(results, list):
        results = "; ".join(str(x) for x in results if str(x).strip()) or "Not mentioned"
    elif not isinstance(results, str) or not results.strip():
        results = "Not mentioned"

    limitations = data.get("limitations", ["Not mentioned"])
    if isinstance(limitations, str) and limitations.strip():
        limitations = [limitations.strip()]
    elif not isinstance(limitations, list) or len(limitations) == 0:
        limitations = ["Not mentioned"]

    return {
        "results": results,
        "limitations": limitations,
    }


if __name__ == "__main__":
    print("Sending test text to Gemini AI...")
    sample_text = """
    Experimental evaluation on the benchmark test set showed that our proposed model
    achieved an accuracy of 91.2% and reduced inference time by 18% compared to the baseline.
    However, our approach was tested only on English documents and requires a high-memory GPU.
    """
    output = extract_results_and_limitations(sample_text)
    print(json.dumps(output, indent=2))