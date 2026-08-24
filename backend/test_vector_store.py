from app.parser import parse_repository
from app.embeddings import create_embeddings
from app.vector_store import store_chunks, search_chunks

from sentence_transformers import SentenceTransformer


repository_id = "test_repository"
repository_path = "test-repo"


# --------------------------------------------------
# 1. Parse the repository
# --------------------------------------------------

chunks = parse_repository(repository_path)

print("Chunks found:", len(chunks))


# --------------------------------------------------
# 2. Create embeddings for the chunks
# --------------------------------------------------

embedded_chunks = create_embeddings(chunks)

print("Embeddings created:", len(embedded_chunks))


# --------------------------------------------------
# 3. Extract the embedding vectors
# --------------------------------------------------

embeddings = [
    chunk["embedding"]
    for chunk in embedded_chunks
]


# --------------------------------------------------
# 4. Store chunks and vectors in ChromaDB
# --------------------------------------------------

count = store_chunks(
    repository_id,
    embedded_chunks,
    embeddings
)

print("Chunks stored in ChromaDB:", count)


# --------------------------------------------------
# 5. Create an embedding for a question
# --------------------------------------------------

model = SentenceTransformer("all-MiniLM-L6-v2")

question = "How does the application start?"

query_embedding = model.encode(question).tolist()


# --------------------------------------------------
# 6. Search ChromaDB
# --------------------------------------------------

results = search_chunks(
    repository_id,
    query_embedding,
    n_results=3
)


# --------------------------------------------------
# 7. Display the search results
# --------------------------------------------------

print("\n===== SEARCH RESULTS =====")

for i in range(len(results["documents"][0])):

    print("\n-------------------------")

    print(
        "File:",
        results["metadatas"][0][i]["file"]
    )

    print(
        "Chunk:",
        results["metadatas"][0][i]["chunk_index"]
    )

    print(
        "Distance:",
        results["distances"][0][i]
    )

    print("Content:")

    print(
        results["documents"][0][i][:500]
    )