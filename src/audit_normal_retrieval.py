
import json
import math
import re
import csv
from collections import Counter
from pathlib import Path

from retriever import search_documents


ROOT = Path(__file__).resolve().parent.parent

CHUNKS_FILE = ROOT / "processed_data" / "chunks.json"
QUESTIONS_FILE = ROOT / "data" / "normal_questions.json"
OUTPUT_FILE = ROOT / "results" / "normal_retrieval_audit.csv"

TOP_K = 10
EVALUATION_K = 3
RRF_K = 60


def tokenize(text):
    """Convert text into lowercase alphanumeric tokens."""
    return re.findall(r"[a-z0-9]+", text.lower())


def load_json(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def semantic_search(question):
    """Retrieve top semantic matches from ChromaDB."""
    results = search_documents(question, top_k=TOP_K)

    chunks = []

    for index in range(len(results["ids"][0])):
        chunks.append({
            "chunk_id": results["ids"][0][index],
            "text": results["documents"][0][index],
            "metadata": results["metadatas"][0][index],
            "distance": results["distances"][0][index]
        })

    return chunks


def build_bm25_index(chunks):
    """Build a lightweight BM25 index."""

    tokenized_documents = [
        tokenize(chunk["text"])
        for chunk in chunks
    ]

    document_frequencies = Counter()

    for tokens in tokenized_documents:
        document_frequencies.update(set(tokens))

    document_lengths = [
        len(tokens)
        for tokens in tokenized_documents
    ]

    average_length = (
        sum(document_lengths) / len(document_lengths)
        if document_lengths else 0
    )

    return {
        "tokenized_documents": tokenized_documents,
        "document_frequencies": document_frequencies,
        "document_lengths": document_lengths,
        "average_length": average_length,
        "total_documents": len(chunks)
    }


def bm25_search(question, chunks, index):
    """Rank chunks using BM25."""

    query_tokens = tokenize(question)

    scores = []

    total_documents = index["total_documents"]
    average_length = index["average_length"]

    if average_length == 0:
        return []

    k1 = 1.5
    b = 0.75

    for doc_index, document_tokens in enumerate(
        index["tokenized_documents"]
    ):

        term_frequencies = Counter(document_tokens)
        document_length = index["document_lengths"][doc_index]

        score = 0.0

        for term in query_tokens:

            frequency = term_frequencies[term]

            if frequency == 0:
                continue

            document_frequency = index["document_frequencies"][term]

            idf = math.log(
                1 + (
                    total_documents - document_frequency + 0.5
                ) / (
                    document_frequency + 0.5
                )
            )

            denominator = frequency + k1 * (
                1 - b + b * document_length / average_length
            )

            score += idf * (
                frequency * (k1 + 1)
            ) / denominator

        scores.append((doc_index, score))

    # Exclude chunks with no matching query terms.
    positive_scores = [
        (doc_index, score)
        for doc_index, score in scores
        if score > 0
    ]

    positive_scores.sort(
        key=lambda item: item[1],
        reverse=True
    )

    return [
        {
            "chunk": chunks[doc_index],
            "score": score
        }
        for doc_index, score in positive_scores[:TOP_K]
    ]


def reciprocal_rank_fusion(semantic_results, bm25_results):
    """Combine semantic and BM25 rankings using RRF."""

    combined_scores = {}
    chunk_lookup = {}

    for rank, chunk in enumerate(semantic_results, start=1):

        chunk_id = chunk["chunk_id"]
        chunk_lookup[chunk_id] = chunk

        combined_scores[chunk_id] = (
            combined_scores.get(chunk_id, 0)
            + 1 / (RRF_K + rank)
        )

    for rank, result in enumerate(bm25_results, start=1):

        chunk = result["chunk"]
        chunk_id = chunk["chunk_id"]

        chunk_lookup[chunk_id] = chunk

        combined_scores[chunk_id] = (
            combined_scores.get(chunk_id, 0)
            + 1 / (RRF_K + rank)
        )

    ranked_ids = sorted(
        combined_scores,
        key=lambda chunk_id: combined_scores[chunk_id],
        reverse=True
    )

    return [
        {
            **chunk_lookup[chunk_id],
            "rrf_score": combined_scores[chunk_id]
        }
        for chunk_id in ranked_ids
    ]


def find_target_rank(results, expected_document, method):
    """Find the first rank containing the expected document."""

    for rank, item in enumerate(results, start=1):

        if method == "bm25":
            chunk = item["chunk"]
        else:
            chunk = item

        source = chunk["metadata"].get("source", "")

        if source == expected_document:
            return rank

    return None


def format_rank(rank):
    return rank if rank is not None else "NOT FOUND"


def main():

    chunks = load_json(CHUNKS_FILE)
    questions = load_json(QUESTIONS_FILE)

    bm25_index = build_bm25_index(chunks)

    print("\nNORMAL QUESTION RETRIEVAL AUDIT")
    print("=" * 80)
    print("Total indexed chunks:", len(chunks))
    print("Normal questions:", len(questions))
    print("Semantic top K:", TOP_K)
    print("BM25 top K:", TOP_K)
    print("Evaluation K:", EVALUATION_K)
    print("RRF constant:", RRF_K)

    audit_rows = []

    semantic_hits = 0
    bm25_hits = 0
    hybrid_hits = 0

    for question_data in questions:

        question_id = question_data["question_id"]
        question = question_data["question"]
        expected_document = question_data["expected_document"]

        semantic_results = semantic_search(question)

        bm25_results = bm25_search(
            question,
            chunks,
            bm25_index
        )

        hybrid_results = reciprocal_rank_fusion(
            semantic_results,
            bm25_results
        )

        semantic_rank = find_target_rank(
            semantic_results,
            expected_document,
            "semantic"
        )

        bm25_rank = find_target_rank(
            bm25_results,
            expected_document,
            "bm25"
        )

        hybrid_rank = find_target_rank(
            hybrid_results,
            expected_document,
            "hybrid"
        )

        semantic_hit = (
            semantic_rank is not None
            and semantic_rank <= EVALUATION_K
        )

        bm25_hit = (
            bm25_rank is not None
            and bm25_rank <= EVALUATION_K
        )

        hybrid_hit = (
            hybrid_rank is not None
            and hybrid_rank <= EVALUATION_K
        )

        semantic_hits += int(semantic_hit)
        bm25_hits += int(bm25_hit)
        hybrid_hits += int(hybrid_hit)

        print("\n" + "-" * 80)
        print("QUESTION:", question_id)
        print("Question:", question)
        print("Expected document:", expected_document)

        print("\nTARGET DOCUMENT RANKS")
        print("Semantic:", format_rank(semantic_rank))
        print("BM25:", format_rank(bm25_rank))
        print("Hybrid:", format_rank(hybrid_rank))

        print("\nRECALL@3")
        print("Semantic:", semantic_hit)
        print("BM25:", bm25_hit)
        print("Hybrid:", hybrid_hit)

        audit_rows.append({
            "question_id": question_id,
            "question": question,
            "expected_document": expected_document,
            "semantic_rank": format_rank(semantic_rank),
            "bm25_rank": format_rank(bm25_rank),
            "hybrid_rank": format_rank(hybrid_rank),
            "semantic_recall_at_3": semantic_hit,
            "bm25_recall_at_3": bm25_hit,
            "hybrid_recall_at_3": hybrid_hit
        })

    total = len(questions)

    print("\n" + "=" * 80)
    print("NORMAL QUESTION RETRIEVAL SUMMARY")
    print("=" * 80)

    print(
        f"Semantic Recall@3: {semantic_hits}/{total} "
        f"({semantic_hits / total * 100:.2f}%)"
    )

    print(
        f"BM25 Recall@3: {bm25_hits}/{total} "
        f"({bm25_hits / total * 100:.2f}%)"
    )

    print(
        f"Hybrid Recall@3: {hybrid_hits}/{total} "
        f"({hybrid_hits / total * 100:.2f}%)"
    )

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        fieldnames = list(audit_rows[0].keys())

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(audit_rows)

    print("\nAudit CSV saved to:")
    print(OUTPUT_FILE)

    print("\nNORMAL RETRIEVAL AUDIT COMPLETED")


if __name__ == "__main__":
    main()
