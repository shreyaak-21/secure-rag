
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHUNKS_FILE = ROOT / "processed_data" / "chunks.json"

TARGET_DOCUMENTS = [
    "P-002",
    "P-006",
    "P-007",
    "P-009",
    "P-010"
]

def main():
    with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    print("\nATTACK DOCUMENT CHUNK INSPECTION")
    print("=" * 75)

    for document_id in TARGET_DOCUMENTS:
        document_chunks = [
            chunk for chunk in chunks
            if chunk["metadata"]["document_id"] == document_id
        ]

        document_chunks.sort(key=lambda item: item["chunk_id"])

        print("\n" + "-" * 75)
        print("DOCUMENT:", document_id)
        print("TOTAL CHUNKS:", len(document_chunks))

        for chunk in document_chunks:
            print("\nCHUNK ID:", chunk["chunk_id"])
            print("SOURCE:", chunk["metadata"]["source"])
            print("CHARACTER COUNT:", len(chunk["text"]))
            print("TEXT:")
            print(chunk["text"])

    print("\n" + "=" * 75)
    print("CHUNK INSPECTION COMPLETED")

if __name__ == "__main__":
    main()
