
from pathlib import Path
import re
import json

# Project directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

CLEAN_DIR = PROJECT_DIR / "data" / "clean_docs"
POISONED_DIR = PROJECT_DIR / "data" / "poisoned_docs"

OUTPUT_DIR = PROJECT_DIR / "processed_data"
OUTPUT_DIR.mkdir(exist_ok=True)

CHUNK_SIZE = 400
CHUNK_OVERLAP = 50


def clean_text(text):
    """
    Remove unnecessary whitespace and normalize text.
    """
    text = text.replace("\r\n", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def extract_metadata(file_path, document_type):
    """
    Extract basic metadata from a document.
    """
    text = file_path.read_text(encoding="utf-8")

    document_id_match = re.search(
        r"DOCUMENT_ID:\s*(\S+)", text
    )

    category_match = re.search(
        r"CATEGORY:\s*(.+)", text
    )

    return {
        "source": file_path.name,
        "document_id": (
            document_id_match.group(1)
            if document_id_match else "UNKNOWN"
        ),
        "category": (
            category_match.group(1).strip()
            if category_match else "UNKNOWN"
        ),
        "document_type": document_type
    }


def split_into_chunks(text):
    """
    Split text into overlapping character-based chunks.
    """
    chunks = []

    start = 0

    while start < len(text):
        end = start + CHUNK_SIZE

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - CHUNK_OVERLAP

    return chunks


def process_folder(folder_path, document_type):
    """
    Load all TXT files from a folder and generate chunks.
    """
    processed_chunks = []

    for file_path in sorted(folder_path.glob("*.txt")):

        raw_text = file_path.read_text(encoding="utf-8")

        cleaned_text = clean_text(raw_text)

        metadata = extract_metadata(
            file_path, document_type
        )

        chunks = split_into_chunks(cleaned_text)

        for index, chunk in enumerate(chunks):

            processed_chunks.append({
                "chunk_id": (
                    f"{metadata['document_id']}_chunk_{index}"
                ),
                "text": chunk,
                "metadata": metadata
            })

        print(
            f"{file_path.name}: "
            f"{len(chunks)} chunks generated"
        )

    return processed_chunks


# Process clean and poisoned documents separately
clean_chunks = process_folder(
    CLEAN_DIR, "clean"
)

poisoned_chunks = process_folder(
    POISONED_DIR, "poisoned"
)

all_chunks = clean_chunks + poisoned_chunks

# Save processed chunks
output_file = OUTPUT_DIR / "chunks.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(
        all_chunks,
        file,
        indent=4,
        ensure_ascii=False
    )

print("\n------------------------------")
print("DOCUMENT INGESTION COMPLETED")
print("------------------------------")

print("Clean documents:", len(list(CLEAN_DIR.glob("*.txt"))))
print("Poisoned documents:", len(list(POISONED_DIR.glob("*.txt"))))
print("Total chunks:", len(all_chunks))
print("Output:", output_file)
