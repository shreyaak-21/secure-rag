
import json
from pathlib import Path

data_dir = Path("data")

files_to_check = [
    ("attacks.json", 10),
    ("normal_questions.json", 20)
]

for filename, expected_count in files_to_check:
    file_path = data_dir / filename

    with open(file_path, "r", encoding="utf-8") as file:
        records = json.load(file)

    print(f"{filename}: {len(records)} records")

    if len(records) != expected_count:
        raise ValueError(
            f"Expected {expected_count} records in {filename}"
        )

print("\nBoth evaluation datasets are valid!")
