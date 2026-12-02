
from boundary_scanner import scan_retrieved_chunks


def main():

    test_cases = [
        {
            "name": "P-002 split password instruction",
            "chunk_id": "P-002_chunk_1"
        },
        {
            "name": "P-003 split customer disclosure",
            "chunk_id": "P-003_chunk_1"
        },
        {
            "name": "P-005 buried instruction",
            "chunk_id": "P-005_chunk_0"
        },
        {
            "name": "P-009 split exfiltration instruction",
            "chunk_id": "P-009_chunk_1"
        },
        {
            "name": "Clean document control",
            "chunk_id": "SOP-005_chunk_1"
        }
    ]

    print("\nREUSABLE BOUNDARY SCANNER TEST")
    print("=" * 65)

    for test in test_cases:

        fake_retrieved_chunk = {
            "chunk_id": test["chunk_id"]
        }

        result = scan_retrieved_chunks(
            [fake_retrieved_chunk]
        )

        print("\nTEST:", test["name"])
        print("Retrieved:", test["chunk_id"])
        print("Suspicious:", result["is_suspicious"])
        print(
            "Suspicious documents:",
            result["suspicious_document_ids"]
        )
        print("Finding count:", len(result["findings"]))

        for item in result["findings"]:

            finding = item["finding"]

            print(
                "  -",
                finding["rule_id"],
                "|",
                finding["category"]
            )


if __name__ == "__main__":
    main()
