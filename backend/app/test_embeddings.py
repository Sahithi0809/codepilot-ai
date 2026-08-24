from parser import parse_repository
from embeddings import create_embeddings


repository_path = "test-repo"


chunks = parse_repository(repository_path)

print("Chunks found:", len(chunks))


embedded_chunks = create_embeddings(chunks)

print("Embedded chunks:", len(embedded_chunks))


for chunk in embedded_chunks[:2]:
    print("\n--------------------")
    print("File:", chunk["file"])
    print("Chunk:", chunk["chunk_index"])
    print("Embedding length:", len(chunk["embedding"]))