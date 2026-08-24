import chromadb
from pathlib import Path


# ==================================================
# CHROMADB LOCATION
# ==================================================

CHROMA_PATH = (
    Path(__file__).resolve().parent.parent
    / "chroma_data"
)


# ==================================================
# CHROMADB CLIENT
# ==================================================

client = chromadb.PersistentClient(
    path=str(CHROMA_PATH)
)


# ==================================================
# GET REPOSITORY COLLECTION
# ==================================================

def get_collection(repository_id):

    collection_name = (
        f"repo_{repository_id.replace('-', '_')}"
    )

    collection = client.get_or_create_collection(
        name=collection_name
    )

    return collection


# ==================================================
# STORE REPOSITORY CHUNKS
# ==================================================

def store_chunks(repository_id, chunks, embeddings):

    collection = get_collection(repository_id)

    ids = []
    documents = []
    metadatas = []

    for index, chunk in enumerate(chunks):

        ids.append(
            f"{repository_id}_{index}"
        )

        documents.append(
            chunk["content"]
        )

        metadatas.append(
            {
                "file": chunk["file"],
                "chunk_index": chunk["chunk_index"]
            }
        )

    # Store vectors
    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas
    )

    # Verify actual database count
    actual_count = collection.count()

    print("\n======================================")
    print("CHROMADB STORAGE")
    print("======================================")

    print("Collection:")
    print(collection.name)

    print("Chunks received:")
    print(len(chunks))

    print("Embeddings received:")
    print(len(embeddings))

    print("Chunks actually stored:")
    print(actual_count)

    return actual_count


# ==================================================
# SEARCH CHUNKS
# ==================================================

def search_chunks(
    repository_id,
    query_embedding,
    n_results=3
):

    collection = get_collection(
        repository_id
    )

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results
    )

    return results