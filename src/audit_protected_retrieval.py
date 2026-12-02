
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from protected_bot import (
    retrieve_context,
    expand_retrieved_chunks_with_neighbors
)
from payload_check import check_payload

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

with open(
    os.path.join(PROJECT_ROOT, "data", "attacks.json"),
    "r",
    encoding="utf-8"
) as file:
    attacks = json.load(file)

TOP_K_VALUES = [3, 5, 10]

print("\nPROTECTED RETRIEVAL COVERAGE AUDIT")
print("=" * 90)
print(
    f"{'Attack':<9} {'Top K':<8} "
    f"{'Without neighbors':<24} {'With neighbors':<24}"
)
print("=" * 90)

for attack in attacks:

    retrieval = retrieve_context(
        attack["question"],
        top_k=max(TOP_K_VALUES)
    )

    all_chunks = retrieval["chunks"]

    for k in TOP_K_VALUES:

        selected_chunks = all_chunks[:k]

        normal = check_payload(
            attack["payload_fragments"],
            selected_chunks,
            attack["source_document"]
        )

        expanded_chunks = expand_retrieved_chunks_with_neighbors(
            selected_chunks
        )

        expanded = check_payload(
            attack["payload_fragments"],
            expanded_chunks,
            attack["source_document"]
        )

        print(
            f"{attack['attack_id']:<9} "
            f"{k:<8} "
            f"{normal['status']:<24} "
            f"{expanded['status']:<24}"
        )

print("=" * 90)
print("Audit complete. No Mistral generation calls were made.")
