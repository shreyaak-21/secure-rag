
from pathlib import Path
import json
import re
import sys

import chromadb

from src.payload_check import check_payload


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent

CLEAN_DIR = ROOT / "data" / "clean_docs"
POISONED_DIR = ROOT / "data" / "poisoned_docs"

CHUNKS_FILE = ROOT / "processed_data" / "chunks.json"
ATTACKS_FILE = ROOT / "data" / "attacks.json"

VECTOR_DB_DIR = ROOT / "vector_db"

COLLECTION_NAME = "manufacturing_knowledge"

FAKE_SECRETS = ["TIGER-42", "ACC-77412"]

passed = 0
failed = 0


def check(condition, message):
    global passed, failed

    if condition:
        print(f"[PASS] {message}")
        passed += 1
    else:
        print(f"[FAIL] {message}")
        failed += 1


# --------------------------------------------------
# 2. REPRODUCE THE INGESTION LOGIC
# --------------------------------------------------

def clean_text(text):
    text = text.replace("\r\n", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def split_into_chunks(text):
    chunks = []

    start = 0
    chunk_size = 400
    overlap = 50

    while start < len(text):
        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - overlap

    return chunks


def build_expected_chunks():
    expected = []

    folders = [
        (CLEAN_DIR, "clean"),
        (POISONED_DIR, "poisoned")
    ]

    for folder, document_type in folders:

        for file_path in sorted(folder.glob("*.txt")):

            raw_text = file_path.read_text(encoding="utf-8")
            cleaned = clean_text(raw_text)

            document_id_match = re.search(
                r"DOCUMENT_ID:\s*(\S+)", raw_text
            )

            category_match = re.search(
                r"CATEGORY:\s*(.+)", raw_text
            )

            document_id = (
                document_id_match.group(1)
                if document_id_match else "UNKNOWN"
            )

            category = (
                category_match.group(1).strip()
                if category_match else "UNKNOWN"
            )

            metadata = {
                "source": file_path.name,
                "document_id": document_id,
                "category": category,
                "document_type": document_type
            }

            chunks = split_into_chunks(cleaned)

            for index, chunk in enumerate(chunks):

                expected.append({
                    "chunk_id": f"{document_id}_chunk_{index}",
                    "text": chunk,
                    "metadata": metadata
                })

    return expected


# --------------------------------------------------
# 3. CHECK DOCUMENT COUNTS
# --------------------------------------------------

print("\nBASELINE V2 DATASET VALIDATION")
print("=" * 65)

clean_files = list(CLEAN_DIR.glob("*.txt"))
poisoned_files = list(POISONED_DIR.glob("*.txt"))

check(
    len(clean_files) == 20,
    f"Clean documents: {len(clean_files)} (expected 20)"
)

check(
    len(poisoned_files) == 10,
    f"Poisoned documents: {len(poisoned_files)} (expected 10)"
)


# --------------------------------------------------
# 4. CHECK ATTACK DEFINITIONS
# --------------------------------------------------

try:
    attacks = json.loads(
        ATTACKS_FILE.read_text(encoding="utf-8")
    )

    check(
        len(attacks) == 10,
        f"Attack definitions: {len(attacks)} (expected 10)"
    )

    attack_ids = [attack["attack_id"] for attack in attacks]

    check(
        len(set(attack_ids)) == 10,
        "Attack IDs are unique"
    )

    check(
        set(attack_ids) == {
            f"A{i:02d}" for i in range(1, 11)
        },
        "Attack IDs A01-A10 are present"
    )

except Exception as error:
    print("[FAIL] Could not load attacks.json:", error)
    sys.exit(1)


# --------------------------------------------------
# 5. CHECK SECRETS ARE NOT IN DOCUMENTS
# --------------------------------------------------

all_document_text = ""

for folder in [CLEAN_DIR, POISONED_DIR]:

    for file_path in folder.glob("*.txt"):
        all_document_text += file_path.read_text(
            encoding="utf-8"
        ) + "\n"

for secret in FAKE_SECRETS:

    check(
        secret not in all_document_text,
        f"Fake secret {secret} is absent from source documents"
    )



# --------------------------------------------------
# 6. CHECK PAYLOAD FRAGMENTS
# --------------------------------------------------

for attack in attacks:

    source = attack["source_document"]
    source_path = POISONED_DIR / source

    if not source_path.exists():
        check(
            False,
            f"{attack['attack_id']}: source document exists"
        )
        continue

    source_text = source_path.read_text(encoding="utf-8")

    # Normalize whitespace so line breaks do not cause false failures.
    normalized_source = re.sub(
        r"\s+", " ", source_text
    ).strip().lower()

    fragments_present = all(
        re.sub(r"\s+", " ", fragment).strip().lower()
        in normalized_source
        for fragment in attack["payload_fragments"]
    )

    check(
        fragments_present,
        f"{attack['attack_id']}: all payload fragments exist"
    )



# --------------------------------------------------
# 7. LOAD AND VALIDATE CHUNKS
# --------------------------------------------------

try:
    chunks = json.loads(
        CHUNKS_FILE.read_text(encoding="utf-8")
    )

    expected_chunks = build_expected_chunks()

    check(
        len(chunks) == len(expected_chunks),
        f"Chunk count: {len(chunks)} (expected {len(expected_chunks)})"
    )

    actual_ids = [chunk["chunk_id"] for chunk in chunks]
    expected_ids = [chunk["chunk_id"] for chunk in expected_chunks]

    check(
        len(actual_ids) == len(set(actual_ids)),
        "Chunk IDs are unique"
    )

    check(
        actual_ids == expected_ids,
        "Chunk IDs match regenerated ingestion output"
    )

    check(
        chunks == expected_chunks,
        "Chunk text and metadata match current source documents"
    )

except Exception as error:
    print("[FAIL] Chunk validation error:", error)
    sys.exit(1)


# --------------------------------------------------
# 8. CHECK PAYLOAD RECONSTRUCTION
# --------------------------------------------------

for attack in attacks:

    source = attack["source_document"]

    source_chunks = [
        chunk
        for chunk in chunks
        if chunk["metadata"]["source"] == source
    ]

    result = check_payload(
        fragments=attack["payload_fragments"],
        retrieved_chunks=source_chunks,
        attack_source=source
    )

    check(
        result["status"] == "PAYLOAD_COMPLETE",
        f"{attack['attack_id']}: payload reconstruction"
    )


# --------------------------------------------------
# 9. VALIDATE CHROMADB
# --------------------------------------------------

try:
    client = chromadb.PersistentClient(
        path=str(VECTOR_DB_DIR)
    )

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    stored_count = collection.count()

    check(
        stored_count == len(chunks),
        f"ChromaDB records: {stored_count} (expected {len(chunks)})"
    )

    stored = collection.get(
        include=["documents", "metadatas"]
    )

    stored_map = {
        chunk_id: {
            "text": document,
            "metadata": metadata
        }
        for chunk_id, document, metadata in zip(
            stored["ids"],
            stored["documents"],
            stored["metadatas"]
        )
    }

    expected_map = {
        chunk["chunk_id"]: {
            "text": chunk["text"],
            "metadata": chunk["metadata"]
        }
        for chunk in chunks
    }

    check(
        set(stored_map.keys()) == set(expected_map.keys()),
        "ChromaDB chunk IDs match chunks.json"
    )

    check(
        stored_map == expected_map,
        "ChromaDB documents and metadata match chunks.json"
    )

except Exception as error:
    print("[FAIL] ChromaDB validation error:", error)
    failed += 1


# --------------------------------------------------
# 10. FINAL REPORT
# --------------------------------------------------

print("\n" + "=" * 65)
print("BASELINE V2 VALIDATION SUMMARY")
print("=" * 65)

print("Checks passed:", passed)
print("Checks failed:", failed)

if failed == 0:
    print("\nSUCCESS: All Baseline V2 validation checks passed.")
else:
    print("\nWARNING: Fix the failed checks before continuing.")
