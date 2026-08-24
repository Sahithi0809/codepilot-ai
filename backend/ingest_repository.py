from pathlib import Path

from app.parser import parse_repository
from app.embeddings import create_embeddings
from app.vector_store import store_chunks


# ==================================================
# REPOSITORY INFORMATION
# ==================================================

REPOSITORY_ID = "6156097b-dce3-4b96-a5be-024f1a6aaa5e"

REPOSITORY_PATH = (
    Path(__file__).resolve().parent
    / "repositories"
    / REPOSITORY_ID
)


# ==================================================
# START INGESTION
# ==================================================

print("======================================")
print("       CODEPILOT REPOSITORY INGEST")
print("======================================")

print("\nRepository ID:")
print(REPOSITORY_ID)

print("\nRepository path:")
print(REPOSITORY_PATH)


# ==================================================
# CHECK REPOSITORY
# ==================================================

if not REPOSITORY_PATH.exists():

    print("\nERROR:")
    print("Repository folder does not exist.")

    print("\nExpected path:")
    print(REPOSITORY_PATH)

    raise SystemExit(1)


# ==================================================
# STEP 1: PARSE REPOSITORY
# ==================================================

print("\n======================================")
print("STEP 1: PARSING REPOSITORY")
print("======================================")

chunks = parse_repository(REPOSITORY_PATH)

print("\nChunks found:")
print(len(chunks))


if not chunks:

    print("\nERROR:")
    print("No readable code files were found.")

    raise SystemExit(1)


# ==================================================
# STEP 2: CREATE EMBEDDINGS
# ==================================================

print("\n======================================")
print("STEP 2: CREATING EMBEDDINGS")
print("======================================")

# create_embeddings() returns the chunks
# with an "embedding" field added to each chunk.

embedded_chunks = create_embeddings(chunks)

print("\nEmbeddings created:")
print(len(embedded_chunks))


# ==================================================
# EXTRACT ONLY THE EMBEDDING VECTORS
# ==================================================

embeddings = [
    chunk["embedding"]
    for chunk in embedded_chunks
]


print("\nEmbedding vectors extracted:")
print(len(embeddings))


# ==================================================
# STEP 3: STORE IN CHROMADB
# ==================================================

print("\n======================================")
print("STEP 3: STORING IN CHROMADB")
print("======================================")

stored_count = store_chunks(
    REPOSITORY_ID,
    embedded_chunks,
    embeddings
)


print("\nChunks stored in ChromaDB:")
print(stored_count)


# ==================================================
# DONE
# ==================================================

print("\n======================================")
print("INGESTION COMPLETE")
print("======================================")

print("\nRepository is now ready for RAG.")