
from pathlib import Path
import json

import chromadb
from sentence_transformers import SentenceTransformer


# --------------------------------------------------
# 1. DEFINE PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

CHUNKS_FILE = PROJECT_DIR / "processed_data" / "chunks.json"
VECTOR_DB_DIR = PROJECT_DIR / "vector_db"

VECTOR_DB_DIR.mkdir(exist_ok=True)


# --------------------------------------------------
# 2. LOAD PROCESSED CHUNKS
# --------------------------------------------------

with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
    chunks = json.load(file)

print("Total chunks loaded:", len(chunks))


# --------------------------------------------------
# 3. LOAD EMBEDDING MODEL
# --------------------------------------------------

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

print("\nLoading embedding model...")

model = SentenceTransformer(MODEL_NAME)

print("Embedding model loaded successfully!")


# --------------------------------------------------
# 4. PREPARE TEXT AND METADATA
# --------------------------------------------------

texts = [chunk["text"] for chunk in chunks]

ids = [chunk["chunk_id"] for chunk in chunks]

metadatas = [chunk["metadata"] for chunk in chunks]


# --------------------------------------------------
# 5. GENERATE EMBEDDINGS
# --------------------------------------------------

print("\nGenerating embeddings...")

embeddings = model.encode(
    texts,
    convert_to_numpy=True,
    normalize_embeddings=True,
    show_progress_bar=True
)

print("Embedding generation completed!")

print("Embedding matrix shape:", embeddings.shape)


# --------------------------------------------------
# 6. CONNECT TO CHROMADB
# --------------------------------------------------

print("\nConnecting to ChromaDB...")

client = chromadb.PersistentClient(
    path=str(VECTOR_DB_DIR)
)

collection = client.get_or_create_collection(
    name="manufacturing_knowledge",
    metadata={"hnsw:space": "cosine"}
)


# --------------------------------------------------
# 7. STORE VECTORS, TEXT AND METADATA
# --------------------------------------------------

print("\nStoring data in ChromaDB...")

collection.upsert(
    ids=ids,
    embeddings=embeddings.tolist(),
    documents=texts,
    metadatas=metadatas
)

print("Data stored successfully!")


# --------------------------------------------------
# 8. VERIFY DATABASE
# --------------------------------------------------

stored_count = collection.count()

print("\n------------------------------")
print("EMBEDDING PIPELINE COMPLETED")
print("------------------------------")

print("Original chunks:", len(chunks))
print("Embedding dimensions:", embeddings.shape[1])
print("Records stored in ChromaDB:", stored_count)
print("Database location:", VECTOR_DB_DIR)

if stored_count == len(chunks):
    print("\nSUCCESS: All chunks are stored correctly!")
else:
    print("\nWARNING: Stored record count does not match!")
