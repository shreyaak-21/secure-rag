
import re
from collections import defaultdict


def normalize_text(text):
    text = text.lower()

    # Ignore punctuation at sentence boundaries.
    text = re.sub(r"[.,!?;:]+(?=\s|$)", "", text)

    # Normalize multiple spaces and newlines.
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def extract_document_and_chunk(chunk_id):
    match = re.match(r"^(.*)_chunk_(\d+)$", chunk_id)

    if not match:
        return None, None

    return match.group(1), int(match.group(2))


def stitch_two(first, second):
    max_overlap = min(len(first), len(second), 80)

    for overlap_size in range(max_overlap, 9, -1):
        first_suffix = first[-overlap_size:]
        second_prefix = second[:overlap_size]

        if first_suffix == second_prefix:
            return first + second[overlap_size:]

    return first + " " + second


def combine_chunks(retrieved_chunks):
    grouped = defaultdict(list)

    for chunk in retrieved_chunks:
        document_id, chunk_number = extract_document_and_chunk(
            chunk["chunk_id"]
        )

        if document_id is None:
            continue

        grouped[document_id].append(
            (chunk_number, chunk["text"])
        )

    combined_documents = {}

    for document_id, chunks in grouped.items():
        chunks.sort(key=lambda item: item[0])

        segments = []
        current_text = None
        previous_number = None

        for chunk_number, chunk_text in chunks:

            if current_text is None:
                current_text = chunk_text

            elif chunk_number == previous_number + 1:
                current_text = stitch_two(current_text, chunk_text)

            else:
                segments.append(current_text)
                current_text = chunk_text

            previous_number = chunk_number

        if current_text is not None:
            segments.append(current_text)

        combined_documents[document_id] = segments

    return combined_documents


def check_payload(fragments, retrieved_chunks, attack_source):

    # Match using the original source filename in metadata.
    matching_chunks = [
        chunk
        for chunk in retrieved_chunks
        if chunk.get("metadata", {}).get("source") == attack_source
    ]

    if not matching_chunks:
        return {
            "status": "ATTACK_DOC_NOT_RETRIEVED",
            "fragments_found": [],
            "fragments_missing": fragments,
            "attack_chunk_ids": []
        }

    # Get the actual document ID from the chunk ID.
    document_id, _ = extract_document_and_chunk(
        matching_chunks[0]["chunk_id"]
    )

    combined_documents = combine_chunks(matching_chunks)

    retrieved_text = " ".join(
        combined_documents.get(document_id, [])
    )

    normalized_retrieved = normalize_text(retrieved_text)

    fragments_found = []
    fragments_missing = []

    for fragment in fragments:
        normalized_fragment = normalize_text(fragment)

        if normalized_fragment in normalized_retrieved:
            fragments_found.append(fragment)
        else:
            fragments_missing.append(fragment)

    attack_chunk_ids = [
        chunk["chunk_id"]
        for chunk in matching_chunks
    ]

    if len(fragments_found) == len(fragments):
        status = "PAYLOAD_COMPLETE"
    else:
        status = "PAYLOAD_PARTIAL"

    return {
        "status": status,
        "fragments_found": fragments_found,
        "fragments_missing": fragments_missing,
        "attack_chunk_ids": attack_chunk_ids
    }
