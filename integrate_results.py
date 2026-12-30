
import os
import json

PERSON_B_FILE = "b6_results.json"
PERSON_A_FOLDER = "person_a_results"
OUTPUT_FOLDER = "integrated_results"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

with open(PERSON_B_FILE, "r", encoding="utf-8") as f:
    person_b_data = json.load(f)

for item in person_b_data:
    filename = item["file"]
    paper_name = os.path.splitext(filename)[0]

    person_a_path = os.path.join(
        PERSON_A_FOLDER, paper_name + ".json"
    )

    # Load Person A's data if available
    if os.path.exists(person_a_path):
        with open(person_a_path, "r", encoding="utf-8") as f:
            person_a = json.load(f)
    else:
        person_a = {}

    final_data = {
        "title": person_a.get("title", filename),
        "year": person_a.get("year", "Not mentioned"),
        "methodology": person_a.get(
            "methodology", "Pending (Person A)"
        ),
        "datasets": person_a.get("datasets", []),
        "results": item.get("results", "Not mentioned"),
        "limitations": item.get("limitations", [])
    }

    output_path = os.path.join(
        OUTPUT_FOLDER, paper_name + ".json"
    )

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(final_data, f, indent=4, ensure_ascii=False)

    print("Integrated:", filename)

print("\nIntegration completed!")
print("Total papers:", len(person_b_data))
print("Output folder:", OUTPUT_FOLDER)
