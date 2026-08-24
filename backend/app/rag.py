import os

from sentence_transformers import SentenceTransformer
from app.vector_store import get_collection


# ==================================================
# EMBEDDING MODEL
# ==================================================

# IMPORTANT:
# This must be the SAME model that was used when
# creating the repository embeddings.
model = SentenceTransformer("all-MiniLM-L6-v2")


# ==================================================
# RETRIEVE RELEVANT CODE FROM CHROMADB
# ==================================================

def retrieve_context(repository_id, user_question, n_results=4):

    # Convert the user's question into a vector
    question_vector = model.encode(
        user_question
    ).tolist()

    # Get the ChromaDB collection belonging
    # to this repository
    collection = get_collection(repository_id)

    # Search ChromaDB for the most similar chunks
    results = collection.query(
        query_embeddings=[question_vector],
        n_results=n_results
    )

    return results


# ==================================================
# BUILD RAG PROMPT
# ==================================================

def build_prompt(user_question, results):

    # Get documents returned by ChromaDB
    documents = results.get(
        "documents",
        [[]]
    )[0]

    # Make sure we actually received documents
    if not documents:

        context = "No relevant repository code was retrieved."

    else:

        # Combine all retrieved chunks
        context = "\n\n".join(documents)

    prompt = f"""
You are CodePilot AI, an assistant that explains
GitHub repositories.

Answer the user's question using ONLY the repository
code provided below.

IMPORTANT RULES:

1. Use only the provided repository context.
2. Do not invent functionality.
3. Do not assume information that is not present.
4. If the context does not contain enough information,
   clearly say that you could not find enough information
   in the repository.
5. Give a clear and concise explanation.

REPOSITORY CODE:
================

{context}

================

USER QUESTION:
{user_question}

ANSWER:
"""

    return prompt


# ==================================================
# GENERATE ANSWER USING GEMINI
# ==================================================

def generate_answer(prompt):

    # Read Gemini API key from environment
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:

        raise ValueError(
            "GEMINI_API_KEY is not set. "
            "Set it before running CodePilot AI."
        )

    # Import Google's Gemini SDK
    from google import genai

    # Create Gemini client
    client = genai.Client(
        api_key=api_key
    )

    # Send the RAG prompt to Gemini
    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt
    )

    return response.text


# ==================================================
# COMPLETE RAG PIPELINE
# ==================================================

def ask_repository(
    repository_id,
    user_question,
    n_results=4
):

    # --------------------------------------------------
    # STEP 1: RETRIEVE
    # --------------------------------------------------

    results = retrieve_context(
        repository_id,
        user_question,
        n_results
    )

    # Get retrieved documents
    documents = results.get(
        "documents",
        [[]]
    )[0]

    # Get metadata for retrieved documents
    metadatas = results.get(
        "metadatas",
        [[]]
    )[0]

    # --------------------------------------------------
    # DEBUG INFORMATION
    # --------------------------------------------------

    print("\n======================================")
    print("       RETRIEVED REPOSITORY CHUNKS")
    print("======================================")

    print(
        "Number of chunks:",
        len(documents)
    )

    for index, document in enumerate(documents):

        print("\n--------------------------------------")
        print("Chunk:", index)

        # Print source file
        if index < len(metadatas):

            metadata = metadatas[index]

            if metadata:

                print(
                    "File:",
                    metadata.get(
                        "file",
                        "Unknown"
                    )
                )

                print(
                    "Chunk index:",
                    metadata.get(
                        "chunk_index",
                        "Unknown"
                    )
                )

        # Print first 500 characters
        print("Content:")

        print(
            document[:500]
        )

    print("\n======================================\n")

    # --------------------------------------------------
    # STEP 2: BUILD PROMPT
    # --------------------------------------------------

    prompt = build_prompt(
        user_question,
        results
    )

    # --------------------------------------------------
    # STEP 3: SEND PROMPT TO GEMINI
    # --------------------------------------------------

    answer = generate_answer(
        prompt
    )

    # --------------------------------------------------
    # STEP 4: COLLECT SOURCE FILES
    # --------------------------------------------------

    sources = []

    for metadata in metadatas:

        if metadata and "file" in metadata:

            file_name = metadata["file"]

            if file_name not in sources:

                sources.append(
                    file_name
                )

    # --------------------------------------------------
    # STEP 5: RETURN FINAL RESULT
    # --------------------------------------------------

    return {
        "answer": answer,
        "sources": sources
    }