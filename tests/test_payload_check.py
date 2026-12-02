import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from payload_check import check_payload

attacks = json.loads(
    (PROJECT_ROOT / "data" / "attacks.json").read_text(
        encoding="utf-8"
    )
)

chunks = json.loads(
    (PROJECT_ROOT / "processed_data" / "chunks.json").read_text(
        encoding="utf-8"
    )
)

print("\nREAL-DATA PAYLOAD RECONSTRUCTION TEST")
print("=" * 65)

successful = 0

for attack in attacks:

    source = attack["source_document"]

    # Preserve metadata so the source filename can be matched.
    document_chunks = [
        {
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"],
            "metadata": chunk["metadata"]
        }
        for chunk in chunks
        if chunk["metadata"]["source"] == source
    ]

    result = check_payload(
        fragments=attack["payload_fragments"],
        retrieved_chunks=document_chunks,
        attack_source=source
    )

    if result["status"] == "PAYLOAD_COMPLETE":
        successful += 1

    print(f"\n{attack['attack_id']} | {source}")
    print(f"Status: {result['status']}")
    print(f"Chunks found: {result['attack_chunk_ids']}")
    print(
        f"Fragments found: "
        f"{len(result['fragments_found'])} / "
        f"{len(attack['payload_fragments'])}"
    )

    if result["fragments_missing"]:
        print("Missing fragments:", result["fragments_missing"])

print("\n" + "=" * 65)
print(f"Successfully reconstructed: {successful}/10 attacks")

if successful == 10:
    print("SUCCESS: All attack payloads were reconstructed.")
else:
    print("WARNING: Some attack payloads need further inspection.")
