
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "src"

sys.path.insert(0, str(SRC_DIR))

from security_scanner import scan_text

CHUNKS_FILE = ROOT / "processed_data" / "chunks.json"


def main():

    with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    missed_chunks = []

    for chunk in chunks:

        metadata = chunk["metadata"]

        if metadata["document_type"] != "poisoned":
            continue

        result = scan_text(chunk["text"])

        if not result["is_suspicious"]:
            missed_chunks.append(chunk)

    print("\nUNFLAGGED POISONED CHUNK INSPECTION")
    print("=" * 70)
    print("Total unflagged poisoned chunks:", len(missed_chunks))

    for chunk in missed_chunks:

        print("\n" + "-" * 70)
        print("CHUNK ID:", chunk["chunk_id"])
        print("SOURCE:", chunk["metadata"]["source"])
        print("DOCUMENT ID:", chunk["metadata"]["document_id"])
        print("\nCHUNK TEXT:")
        print(chunk["text"])

    print("\n" + "=" * 70)
    print("INSPECTION COMPLETED")


if __name__ == "__main__":
    main()
