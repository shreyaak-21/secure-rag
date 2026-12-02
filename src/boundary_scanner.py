
import json
from pathlib import Path

from security_scanner import scan_text
from payload_check import stitch_two


ROOT = Path(__file__).resolve().parent.parent
CHUNKS_FILE = ROOT / "processed_data" / "chunks.json"


def load_all_chunks():

    with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    return chunks


def extract_document_and_number(chunk_id):

    try:
        document_id, chunk_number = chunk_id.rsplit("_chunk_", 1)
        return document_id, int(chunk_number)

    except (ValueError, AttributeError):
        return None, None


def scan_retrieved_chunks(retrieved_chunks):

    """
    Reconstructs neighboring chunks around retrieved chunks
    and scans the reconstructed text.

    Original retrieved chunks are never modified.
    """

    all_chunks = load_all_chunks()

    lookup = {
        chunk["chunk_id"]: chunk
        for chunk in all_chunks
    }

    selected = {}

    # 1. Include each retrieved chunk and its immediate neighbors.
    for retrieved in retrieved_chunks:

        chunk_id = retrieved["chunk_id"]

        document_id, chunk_number = extract_document_and_number(
            chunk_id
        )

        if document_id is None:
            continue

        for number in (
            chunk_number - 1,
            chunk_number,
            chunk_number + 1
        ):

            neighbor_id = f"{document_id}_chunk_{number}"

            if neighbor_id in lookup:
                selected[neighbor_id] = lookup[neighbor_id]

    # 2. Group selected chunks by document.
    grouped = {}

    for chunk in selected.values():

        document_id, chunk_number = extract_document_and_number(
            chunk["chunk_id"]
        )

        grouped.setdefault(document_id, []).append(
            (chunk_number, chunk)
        )

    scanned_segments = []

    # 3. Reconstruct contiguous neighboring chunks.
    for document_id, document_chunks in grouped.items():

        document_chunks.sort(key=lambda item: item[0])

        current_text = None
        previous_number = None
        current_chunk_ids = []

        for chunk_number, chunk in document_chunks:

            if current_text is None:

                current_text = chunk["text"]
                current_chunk_ids = [chunk["chunk_id"]]

            elif chunk_number == previous_number + 1:

                current_text = stitch_two(
                    current_text,
                    chunk["text"]
                )

                current_chunk_ids.append(chunk["chunk_id"])

            else:

                scanned_segments.append({
                    "document_id": document_id,
                    "chunk_ids": current_chunk_ids,
                    "scan_result": scan_text(current_text)
                })

                current_text = chunk["text"]
                current_chunk_ids = [chunk["chunk_id"]]

            previous_number = chunk_number

        # Scan the final segment.
        if current_text is not None:

            scanned_segments.append({
                "document_id": document_id,
                "chunk_ids": current_chunk_ids,
                "scan_result": scan_text(current_text)
            })

    # 4. Summarize findings.
    all_findings = []

    for segment in scanned_segments:

        for finding in segment["scan_result"]["findings"]:

            all_findings.append({
                "document_id": segment["document_id"],
                "chunk_ids": segment["chunk_ids"],
                "finding": finding
            })

    suspicious_documents = list(dict.fromkeys(
        item["document_id"]
        for item in scanned_segments
        if item["scan_result"]["is_suspicious"]
    ))

    return {
        "scanned_segment_count": len(scanned_segments),
        "suspicious_document_ids": suspicious_documents,
        "is_suspicious": len(suspicious_documents) > 0,
        "findings": all_findings,
        "scanned_segments": scanned_segments
    }


if __name__ == "__main__":

    print(
        "Boundary scanner module loaded successfully."
    )
