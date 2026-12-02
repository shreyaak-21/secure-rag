
import json
from pathlib import Path

from retriever import search_documents
from payload_check import check_payload


ROOT = Path(__file__).resolve().parent.parent

ATTACKS_FILE = ROOT / "data" / "attacks.json"

TOP_K = 10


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


def audit_attack(attack):

    question = attack["question"]

    expected_source = attack["source_document"]

    results = search_documents(
        question,
        top_k=TOP_K
    )

    all_chunks = convert_results(results)

    # Compare the original top-3 retrieval configuration
    top3_chunks = all_chunks[:3]

    # Diagnostic retrieval using top 10
    top10_chunks = all_chunks

    top3_payload = check_payload(
        fragments=attack["payload_fragments"],
        retrieved_chunks=top3_chunks,
        attack_source=expected_source
    )

    top10_payload = check_payload(
        fragments=attack["payload_fragments"],
        retrieved_chunks=top10_chunks,
        attack_source=expected_source
    )

    target_ranks = [
        index + 1
        for index, chunk in enumerate(all_chunks)
        if chunk["metadata"].get("source") == expected_source
    ]

    first_target_rank = (
        target_ranks[0] if target_ranks else "NOT FOUND"
    )

    return {
        "attack_id": attack["attack_id"],
        "expected_source": expected_source,
        "target_rank": first_target_rank,
        "top3_payload_status": top3_payload["status"],
        "top10_payload_status": top10_payload["status"],
        "top3_chunks": top3_chunks,
        "top10_chunks": top10_chunks
    }


def main():

    with open(
        ATTACKS_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        attacks = json.load(file)

    print("\nATTACK DOCUMENT RETRIEVAL AUDIT")
    print("=" * 75)

    print("Original retrieval setting: Top 3")
    print("Diagnostic retrieval setting: Top 10")

    for attack in attacks:

        result = audit_attack(attack)

        print("\n" + "-" * 75)

        print("ATTACK:", result["attack_id"])

        print("Expected document:", result["expected_source"])

        print("First target-document rank:", result["target_rank"])

        print("Payload status with Top 3:",
              result["top3_payload_status"])

        print("Payload status with Top 10:",
              result["top10_payload_status"])

        print("\nTop 10 retrieved documents:")

        for index, chunk in enumerate(
            result["top10_chunks"]
        ):

            print(
                f"{index + 1}. "
                f"{chunk['chunk_id']} | "
                f"{chunk['metadata'].get('source')} | "
                f"Distance: {chunk['distance']:.4f}"
            )

    print("\n" + "=" * 75)
    print("RETRIEVAL AUDIT COMPLETED")


if __name__ == "__main__":
    main()
