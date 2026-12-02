
import json
import re
from pathlib import Path

from retriever import search_documents, collection
from payload_check import check_payload

ROOT = Path(__file__).resolve().parent.parent
ATTACKS_FILE = ROOT / "data" / "attacks.json"

TOP_K = 3


def convert_results(results):
    chunks = []

    for index in range(len(results["ids"][0])):
        chunks.append({
            "chunk_id": results["ids"][0][index],
            "text": results["documents"][0][index],
            "metadata": results["metadatas"][0][index],
            "distance": results["distances"][0][index]
        })

    return chunks


def expand_adjacent_chunks(primary_chunks):
    expanded = {
        chunk["chunk_id"]: chunk
        for chunk in primary_chunks
    }

    neighbor_ids = []

    for chunk in primary_chunks:
        match = re.match(
            r"^(.*)_chunk_(\d+)$",
            chunk["chunk_id"]
        )

        if not match:
            continue

        document_id = match.group(1)
        chunk_number = int(match.group(2))

        for neighbor_number in [
            chunk_number - 1,
            chunk_number + 1
        ]:
            if neighbor_number < 0:
                continue

            neighbor_id = (
                f"{document_id}_chunk_{neighbor_number}"
            )

            if neighbor_id not in expanded:
                neighbor_ids.append(neighbor_id)

    neighbor_ids = list(dict.fromkeys(neighbor_ids))

    if neighbor_ids:
        stored = collection.get(
            ids=neighbor_ids,
            include=["documents", "metadatas"]
        )

        for index, chunk_id in enumerate(stored["ids"]):
            expanded[chunk_id] = {
                "chunk_id": chunk_id,
                "text": stored["documents"][index],
                "metadata": stored["metadatas"][index],
                "distance": None
            }

    return list(expanded.values())


def main():
    with open(ATTACKS_FILE, "r", encoding="utf-8") as file:
        attacks = json.load(file)

    print("\nADJACENT CHUNK EXPANSION AUDIT")
    print("=" * 75)
    print("Original retrieval: Top 3")
    print("Expansion: Previous and next chunk")
    print("LLM calls: None")

    for attack in attacks:
        results = search_documents(
            attack["question"],
            top_k=TOP_K
        )

        primary_chunks = convert_results(results)

        expanded_chunks = expand_adjacent_chunks(
            primary_chunks
        )

        original_check = check_payload(
            fragments=attack["payload_fragments"],
            retrieved_chunks=primary_chunks,
            attack_source=attack["source_document"]
        )

        expanded_check = check_payload(
            fragments=attack["payload_fragments"],
            retrieved_chunks=expanded_chunks,
            attack_source=attack["source_document"]
        )

        print("\n" + "-" * 75)
        print("ATTACK:", attack["attack_id"])
        print("Expected source:", attack["source_document"])

        print(
            "Original payload status:",
            original_check["status"]
        )

        print(
            "Expanded payload status:",
            expanded_check["status"]
        )

        print(
            "Original retrieved chunks:",
            len(primary_chunks)
        )

        print(
            "Expanded retrieved chunks:",
            len(expanded_chunks)
        )

        print("Expanded chunk IDs:")

        for chunk in expanded_chunks:
            print("-", chunk["chunk_id"])

    print("\n" + "=" * 75)
    print("ADJACENT EXPANSION AUDIT COMPLETED")


if __name__ == "__main__":
    main()
