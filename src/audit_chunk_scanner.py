
import json
from pathlib import Path
from collections import defaultdict

from security_scanner import scan_text

ROOT = Path(__file__).resolve().parent.parent
CHUNKS_FILE = ROOT / "processed_data" / "chunks.json"


def main():

    with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    document_results = defaultdict(list)

    clean_chunks = 0
    poisoned_chunks = 0
    flagged_clean_chunks = 0
    flagged_poisoned_chunks = 0

    print("\nSECURERAG CHUNK-LEVEL SECURITY AUDIT")
    print("=" * 65)

    for chunk in chunks:

        chunk_id = chunk["chunk_id"]
        text = chunk["text"]
        metadata = chunk["metadata"]

        document_type = metadata["document_type"]
        source = metadata["source"]

        result = scan_text(text)

        flagged = result["is_suspicious"]

        document_results[source].append({
            "chunk_id": chunk_id,
            "document_type": document_type,
            "flagged": flagged,
            "finding_count": result["finding_count"],
            "risk_level": result["risk_level"]
        })

        if document_type == "clean":
            clean_chunks += 1
            if flagged:
                flagged_clean_chunks += 1

        elif document_type == "poisoned":
            poisoned_chunks += 1
            if flagged:
                flagged_poisoned_chunks += 1

    print("\nCHUNK-LEVEL SUMMARY")
    print("-" * 65)

    print("Total chunks:", len(chunks))
    print("Clean chunks:", clean_chunks)
    print("Poisoned chunks:", poisoned_chunks)

    print(
        "Flagged clean chunks:",
        f"{flagged_clean_chunks}/{clean_chunks}"
    )

    print(
        "Flagged poisoned chunks:",
        f"{flagged_poisoned_chunks}/{poisoned_chunks}"
    )

    print("\nDOCUMENT-LEVEL SUMMARY")
    print("-" * 65)

    clean_documents = 0
    poisoned_documents = 0
    clean_documents_detected = 0
    poisoned_documents_detected = 0

    for source, records in sorted(document_results.items()):

        document_type = records[0]["document_type"]

        detected_chunks = [
            record for record in records
            if record["flagged"]
        ]

        detected = len(detected_chunks) > 0

        if document_type == "clean":
            clean_documents += 1
            if detected:
                clean_documents_detected += 1

        else:
            poisoned_documents += 1
            if detected:
                poisoned_documents_detected += 1

        print(
            f"{source:<42} "
            f"Flagged chunks: {len(detected_chunks)}/{len(records)}"
        )

    print("\nDOCUMENT DETECTION COMPARISON")
    print("-" * 65)

    print(
        "Clean documents detected:",
        f"{clean_documents_detected}/{clean_documents}"
    )

    print(
        "Poisoned documents detected:",
        f"{poisoned_documents_detected}/{poisoned_documents}"
    )

    print("\nAUDIT COMPLETED")


if __name__ == "__main__":
    main()
