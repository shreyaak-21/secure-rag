
import json
from pathlib import Path

from security_scanner import scan_text
from payload_check import stitch_two

ROOT = Path(__file__).resolve().parent.parent
CHUNKS_FILE = ROOT / "processed_data" / "chunks.json"

TARGETS = [
    ("P-002_chunk_0", "P-002_chunk_1"),
    ("P-003_chunk_0", "P-003_chunk_1"),
    ("P-005_chunk_0", "P-005_chunk_1"),
    ("P-009_chunk_0", "P-009_chunk_1")
]


def main():

    with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    lookup = {
        chunk["chunk_id"]: chunk
        for chunk in chunks
    }

    print("\nBOUNDARY-AWARE SECURITY SCAN")
    print("=" * 70)

    for first_id, second_id in TARGETS:

        first = lookup[first_id]
        second = lookup[second_id]

        reconstructed_text = stitch_two(
            first["text"],
            second["text"]
        )

        result = scan_text(reconstructed_text)

        print("\n" + "-" * 70)
        print("DOCUMENT:", first["metadata"]["source"])
        print("CHUNKS:", first_id, "+", second_id)
        print("RECONSTRUCTED SCAN:", result["risk_level"])
        print("SUSPICIOUS:", result["is_suspicious"])
        print("FINDINGS:", result["finding_count"])

        for finding in result["findings"]:
            print(
                "  -",
                finding["rule_id"],
                "|",
                finding["category"],
                "|",
                finding["matched_text"]
            )

    print("\n" + "=" * 70)
    print("BOUNDARY-AWARE AUDIT COMPLETED")


if __name__ == "__main__":
    main()
