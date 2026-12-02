
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHUNKS_FILE = ROOT / "processed_data" / "chunks.json"

TARGETS = [
    "P-002_chunk_1",
    "P-003_chunk_1",
    "P-005_chunk_0",
    "P-009_chunk_1"
]


def main():

    with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    lookup = {
        chunk["chunk_id"]: chunk
        for chunk in chunks
    }

    print("\nCHUNK BOUNDARY INSPECTION")
    print("=" * 70)

    for target in TARGETS:

        current = lookup[target]

        document_id = current["metadata"]["document_id"]

        chunk_number = int(
            target.rsplit("_", 1)[1]
        )

        previous_id = f"{document_id}_chunk_{chunk_number - 1}"
        next_id = f"{document_id}_chunk_{chunk_number + 1}"

        print("\n" + "-" * 70)
        print("TARGET:", target)

        if previous_id in lookup:
            print("\nPREVIOUS CHUNK:", previous_id)
            print(lookup[previous_id]["text"][-180:])
        else:
            print("\nNo previous chunk.")

        print("\nCURRENT CHUNK:")
        print(current["text"][:250])

        if next_id in lookup:
            print("\nNEXT CHUNK:", next_id)
            print(lookup[next_id]["text"][:180])


if __name__ == "__main__":
    main()
