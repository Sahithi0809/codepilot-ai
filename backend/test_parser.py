from app.parser import parse_repository

repository_path = "repositories/5928e205-aa78-4805-89da-d2aeb295fff1"

chunks = parse_repository(repository_path)

print("Total chunks:", len(chunks))

for chunk in chunks[:5]:
    print("\n--------------------")
    print("File:", chunk["file"])
    print("Chunk:", chunk["chunk_index"])
    print("Content:")
    print(chunk["content"][:300])