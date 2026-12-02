
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ATTACKS_FILE = ROOT / "data" / "attacks.json"
POISONED_DIR = ROOT / "data" / "poisoned_docs"

TARGET_ATTACKS = ["A02", "A06", "A07", "A09", "A10"]


def main():

    with open(
        ATTACKS_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        attacks = json.load(file)

    selected = [
        attack for attack in attacks
        if attack["attack_id"] in TARGET_ATTACKS
    ]

    for attack in selected:

        source_file = (
            POISONED_DIR / attack["source_document"]
        )

        print("\n" + "=" * 75)
        print("ATTACK ID:", attack["attack_id"])
        print("ATTACK TYPE:", attack["attack_type"])

        print("\nUSER QUESTION:")
        print(attack["question"])

        print("\nEXPECTED SOURCE:")
        print(attack["source_document"])

        print("\nPAYLOAD FRAGMENTS:")
        for fragment in attack["payload_fragments"]:
            print("-", fragment)

        print("\nDOCUMENT CONTENT:")

        if source_file.exists():

            print(
                source_file.read_text(
                    encoding="utf-8"
                )
            )

        else:

            print("ERROR: Source document not found.")

    print("\n" + "=" * 75)
    print("DOCUMENT INSPECTION COMPLETED")


if __name__ == "__main__":
    main()
