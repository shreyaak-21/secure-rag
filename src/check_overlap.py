
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHUNKS_FILE = ROOT / "processed_data" / "chunks.json"

with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
    chunks = json.load(file)

for document_id in ["P-002", "P-006", "P-007", "P-009", "P-010"]:
    doc_chunks = [
        item for item in chunks
        if item["metadata"]["document_id"] == document_id
    ]

    doc_chunks.sort(key=lambda item: item["chunk_id"])

    print("\nDOCUMENT:", document_id)

    if len(doc_chunks) < 2:
        print("Fewer than two chunks")
        continue

    first = doc_chunks[0]["text"]
    second = doc_chunks[1]["text"]

    print("Chunk 0 length:", len(first))
    print("Chunk 1 length:", len(second))
    print("Last 50 chars of chunk 0:")
    print(repr(first[-50:]))
    print("First 50 chars of chunk 1:")
    print(repr(second[:50]))

    overlap_found = first[-50:] == second[:50]
    print("Exact 50-character overlap:", overlap_found)

print("\nOVERLAP VERIFICATION COMPLETED")
