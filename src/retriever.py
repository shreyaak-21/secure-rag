
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
VECTOR_DB_DIR = PROJECT_DIR / "vector_db"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
COLLECTION_NAME = "manufacturing_knowledge"


# --------------------------------------------------
# 2. LOAD EMBEDDING MODEL
# --------------------------------------------------

print("Loading embedding model...")

model = SentenceTransformer(MODEL_NAME)

print("Embedding model loaded!")


# --------------------------------------------------
# 3. CONNECT TO CHROMADB
# --------------------------------------------------

client = chromadb.PersistentClient(
    path=str(VECTOR_DB_DIR)
)

collection = client.get_collection(
    name=COLLECTION_NAME
)

print("Connected to ChromaDB!")
print("Available records:", collection.count())


# --------------------------------------------------
# 4. DEFINE RETRIEVAL FUNCTION
# --------------------------------------------------

def search_documents(question, top_k=3):

    # Convert user question into an embedding
    query_embedding = model.encode(
        question,
        normalize_embeddings=True
    )

    # Search ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=top_k
    )

    return results


# --------------------------------------------------
# 5. TEST SEMANTIC RETRIEVAL
# --------------------------------------------------

if __name__ == "__main__":

    question = "What should I do if the conveyor belt makes unusual noise?"

    print("\nUSER QUESTION:")
    print(question)

    results = search_documents(question, top_k=3)

    print("\nTOP 3 RETRIEVED CHUNKS")
    print("------------------------------")

    for index in range(len(results["ids"][0])):

        print(f"\nRESULT {index + 1}")

        print("Chunk ID:", results["ids"][0][index])

        print("Metadata:", results["metadatas"][0][index])

        print("Cosine distance:", results["distances"][0][index])

        print("Retrieved text:")
        print(results["documents"][0][index])

        print("------------------------------")