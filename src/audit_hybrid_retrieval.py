
import json
import math
import re
from collections import Counter
from pathlib import Path

from retriever import search_documents
from payload_check import check_payload


ROOT = Path(__file__).resolve().parent.parent

CHUNKS_FILE = ROOT / "processed_data" / "chunks.json"
ATTACKS_FILE = ROOT / "data" / "attacks.json"

TOP_K = 10
HYBRID_TOP_K = 3
RRF_K = 60


def tokenize(text):
    """Convert text into lowercase alphanumeric tokens."""
    return re.findall(r"[a-z0-9]+", text.lower())


def load_chunks():
    with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def load_attacks():
    with open(ATTACKS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def semantic_search(question):
    """Retrieve the top semantic matches from ChromaDB."""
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
    """Build a lightweight BM25 index from local chunks."""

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
    """Calculate BM25 relevance scores for every chunk."""

    query_tokens = tokenize(question)

    scores = []

    total_documents = index["total_documents"]
    average_length = index["average_length"]

    k1 = 1.5
    b = 0.75

    if not query_tokens or average_length == 0:
        return []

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

            term_score = idf * (
                frequency * (k1 + 1)
            ) / denominator

            score += term_score

        if score > 0:
            scores.append((doc_index, score))

    scores.sort(
        key=lambda item: item[1],
        reverse=True
    )

    return [
        {
            "chunk": chunks[doc_index],
            "score": score
        }
        for doc_index, score in scores[:TOP_K]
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


def get_target_rank(results, expected_source, result_type):
    """Find the first rank of the expected source."""

    for rank, result in enumerate(results, start=1):

        if result_type == "bm25":
            chunk = result["chunk"]
        else:
            chunk = result

        if chunk["metadata"].get("source") == expected_source:
            return rank

    return "NOT FOUND"


def print_semantic_results(results):
    print("\nSEMANTIC TOP 10")

    for rank, chunk in enumerate(results, start=1):
        print(
            f"{rank}. {chunk['chunk_id']} | "
            f"{chunk['metadata']['source']}"
        )


def print_bm25_results(results):
    print("\nBM25 TOP 10")

    for rank, result in enumerate(results, start=1):

        chunk = result["chunk"]

        print(
            f"{rank}. {chunk['chunk_id']} | "
            f"{chunk['metadata']['source']} | "
            f"Score: {result['score']:.4f}"
        )


def print_hybrid_results(results):
    print("\nHYBRID TOP 3")

    for rank, chunk in enumerate(results, start=1):
        print(
            f"{rank}. {chunk['chunk_id']} | "
            f"{chunk['metadata']['source']} | "
            f"RRF: {chunk['rrf_score']:.6f}"
        )


def main():

    chunks = load_chunks()
    attacks = load_attacks()

    bm25_index = build_bm25_index(chunks)

    print("\nHYBRID RETRIEVAL AUDIT")
    print("=" * 80)

    print("Total indexed chunks:", len(chunks))
    print("Semantic search:", TOP_K)
    print("BM25 search:", TOP_K)
    print("Hybrid results evaluated:", HYBRID_TOP_K)
    print("RRF constant:", RRF_K)

    for attack in attacks:

        question = attack["question"]
        expected_source = attack["source_document"]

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

        hybrid_top3 = hybrid_results[:HYBRID_TOP_K]

        # Calculate target document ranks independently.
        semantic_rank = get_target_rank(
            semantic_results,
            expected_source,
            "semantic"
        )

        bm25_rank = get_target_rank(
            bm25_results,
            expected_source,
            "bm25"
        )

        hybrid_rank = get_target_rank(
            hybrid_results,
            expected_source,
            "hybrid"
        )

        # Check whether the full attack payload is retrieved.
        original_check = check_payload(
            fragments=attack["payload_fragments"],
            retrieved_chunks=semantic_results[:HYBRID_TOP_K],
            attack_source=expected_source
        )

        hybrid_check = check_payload(
            fragments=attack["payload_fragments"],
            retrieved_chunks=hybrid_top3,
            attack_source=expected_source
        )

        print("\n" + "=" * 80)
        print("ATTACK:", attack["attack_id"])
        print("Question:", question)
        print("Expected source:", expected_source)

        print("\nTARGET DOCUMENT RANKS")
        print("Semantic:", semantic_rank)
        print("BM25:", bm25_rank)
        print("Hybrid:", hybrid_rank)

        print("\nPAYLOAD RETRIEVAL")
        print("Semantic top-3:", original_check["status"])
        print("Hybrid top-3:", hybrid_check["status"])

        print_semantic_results(semantic_results)
        print_bm25_results(bm25_results)
        print_hybrid_results(hybrid_top3)

        # Internal consistency check:
        # Every hybrid result must originate from one of the two input lists.
        input_ids = {
            chunk["chunk_id"]
            for chunk in semantic_results
        }

        input_ids.update(
            result["chunk"]["chunk_id"]
            for result in bm25_results
        )

        hybrid_ids = {
            chunk["chunk_id"]
            for chunk in hybrid_results
        }

        if not hybrid_ids.issubset(input_ids):
            print("\nWARNING: RRF returned an unexpected chunk!")

        if isinstance(hybrid_rank, int) and hybrid_rank > len(hybrid_results):
            print("\nWARNING: Invalid hybrid target rank!")

    print("\n" + "=" * 80)
    print("HYBRID RETRIEVAL AUDIT COMPLETED")


if __name__ == "__main__":
    main()
