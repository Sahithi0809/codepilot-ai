from fastapi import FastAPI
from pydantic import BaseModel
import subprocess
import uuid
from pathlib import Path

from app.parser import parse_repository
from app.embeddings import create_embeddings
from app.vector_store import store_chunks
from app.rag import ask_repository


# ==================================================
# FASTAPI APPLICATION
# ==================================================

app = FastAPI(
    title="CodePilot AI",
    description="AI-powered GitHub repository analysis API",
    version="1.0.0"
)


# ==================================================
# REQUEST MODELS
# ==================================================

class RepositoryRequest(BaseModel):
    github_url: str


class RepositoryQuestionRequest(BaseModel):
    repository_id: str
    question: str


# ==================================================
# HEALTH CHECK
# ==================================================

@app.get("/health")
def health_check():
    return {
        "status": "CodePilot AI backend is running"
    }


# ==================================================
# CLONE + PARSE + EMBED + STORE REPOSITORY
# ==================================================

@app.post("/repository/clone")
def clone_repository(request: RepositoryRequest):

    # Create a unique ID for this repository
    repository_id = str(uuid.uuid4())

    # Where the GitHub repository will be cloned
    repository_path = (
        Path(__file__).resolve().parent.parent
        / "repositories"
        / repository_id
    )

    try:

        # ==================================================
        # STEP 1: CLONE
        # ==================================================

        print("\n======================================")
        print("STEP 1: CLONING REPOSITORY")
        print("======================================")

        print("GitHub URL:")
        print(request.github_url)

        subprocess.run(
            [
                "git",
                "clone",
                request.github_url,
                str(repository_path)
            ],
            check=True,
            capture_output=True,
            text=True
        )

        print("Repository cloned successfully.")


        # ==================================================
        # STEP 2: PARSE
        # ==================================================

        print("\n======================================")
        print("STEP 2: PARSING REPOSITORY")
        print("======================================")

        chunks = parse_repository(
            repository_path
        )

        print("Chunks found:")
        print(len(chunks))


        # If no code was found
        if not chunks:

            return {
                "message": "Repository cloned but no readable files were found",
                "repository_id": repository_id,
                "chunk_count": 0,
                "stored_chunks": 0
            }


        # ==================================================
        # STEP 3: CREATE EMBEDDINGS
        # ==================================================

        print("\n======================================")
        print("STEP 3: CREATING EMBEDDINGS")
        print("======================================")

        texts = [
            chunk["content"]
            for chunk in chunks
        ]

        embeddings = create_embeddings(
            texts
        )

        print("Embeddings created:")
        print(len(embeddings))


        # ==================================================
        # STEP 4: STORE IN CHROMADB
        # ==================================================

        print("\n======================================")
        print("STEP 4: STORING IN CHROMADB")
        print("======================================")

        stored_count = store_chunks(
            repository_id,
            chunks,
            embeddings
        )

        print("Chunks stored:")
        print(stored_count)


        # ==================================================
        # SUCCESS
        # ==================================================

        print("\n======================================")
        print("REPOSITORY READY FOR RAG")
        print("======================================")

        return {
            "message": "Repository cloned and indexed successfully",
            "repository_id": repository_id,
            "chunk_count": len(chunks),
            "stored_chunks": stored_count
        }


    # ==================================================
    # GIT CLONE ERROR
    # ==================================================

    except subprocess.CalledProcessError as error:

        print("\nGit clone failed:")
        print(error.stderr)

        return {
            "message": "Failed to clone repository",
            "error": error.stderr
        }


    # ==================================================
    # OTHER ERROR
    # ==================================================

    except Exception as error:

        print("\nRepository processing failed:")
        print(str(error))

        return {
            "message": "Repository processing failed",
            "error": str(error)
        }


# ==================================================
# ASK QUESTION ABOUT REPOSITORY
# ==================================================

@app.post("/repository/ask")
def ask_question(
    request: RepositoryQuestionRequest
):

    try:

        print("\n======================================")
        print("CODEPILOT RAG QUESTION")
        print("======================================")

        print("Repository ID:")
        print(request.repository_id)

        print("Question:")
        print(request.question)


        # ==================================================
        # ASK RAG SYSTEM
        # ==================================================

        result = ask_repository(
            repository_id=request.repository_id,
            user_question=request.question,
            n_results=4
        )


        # ==================================================
        # RETURN ANSWER
        # ==================================================

        return {
            "repository_id": request.repository_id,
            "question": request.question,
            "answer": result["answer"],
            "sources": result["sources"]
        }


    except Exception as error:

        print("\nRAG ERROR:")
        print(str(error))

        return {
            "message": "Failed to answer repository question",
            "error": str(error)
        }