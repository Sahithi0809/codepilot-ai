from app.rag import ask_repository


# Repository ID created when we cloned the GitHub repository
REPOSITORY_ID = "6156097b-dce3-4b96-a5be-024f1a6aaa5e"


# Question we want to ask about the repository
QUESTION = "What does this repository do?"


print("===================================")
print("        CodePilot AI - RAG Test")
print("===================================")

print("\nQuestion:")
print(QUESTION)

print("\nSearching repository...\n")


try:

    result = ask_repository(
        repository_id=REPOSITORY_ID,
        user_question=QUESTION,
        n_results=4
    )

    print("===================================")
    print("ANSWER")
    print("===================================")

    print(result["answer"])

    print("\n===================================")
    print("SOURCE FILES")
    print("===================================")

    for source in result["sources"]:
        print("-", source)


except Exception as error:

    print("\n===================================")
    print("ERROR")
    print("===================================")

    print(error)