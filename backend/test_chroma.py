from app.vector_store import get_collection


# This is the repository ID returned when we cloned
# the AI-Recipe-Generator repository.
REPOSITORY_ID = "6156097b-dce3-4b96-a5be-024f1a6aaa5e"


print("======================================")
print("        CHROMADB DEBUG TEST")
print("======================================")

print("\nRepository ID:")
print(REPOSITORY_ID)


# Get the collection for this repository
collection = get_collection(REPOSITORY_ID)


print("\nCollection name:")
print(collection.name)


print("\nNumber of stored documents:")
print(collection.count())


print("\nStored data:")

if collection.count() == 0:

    print("NO DOCUMENTS FOUND.")

else:

    results = collection.get(
        include=["documents", "metadatas"]
    )

    documents = results.get(
        "documents",
        []
    )

    metadatas = results.get(
        "metadatas",
        []
    )

    for index, document in enumerate(documents):

        print("\n----------------------------------")
        print("Document:", index)

        if index < len(metadatas):

            print(
                "File:",
                metadatas[index].get(
                    "file",
                    "Unknown"
                )
            )

        print("Content:")
        print(document[:500])

print("\n======================================")