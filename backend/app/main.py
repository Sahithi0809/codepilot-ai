from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

import subprocess
import uuid
import shutil
from pathlib import Path

from app.parser import parse_repository
from app.embeddings import create_embeddings
from app.vector_store import store_chunks
from app.rag import ask_repository


# ============================================================
# PATHS
# ============================================================

APP_DIR = Path(__file__).resolve().parent
BACKEND_DIR = APP_DIR.parent
PROJECT_DIR = BACKEND_DIR.parent

FRONTEND_DIR = PROJECT_DIR / "frontend"
REPOSITORIES_DIR = BACKEND_DIR / "repositories"


# Make sure repositories folder exists
REPOSITORIES_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# FASTAPI
# ============================================================

app = FastAPI(
    title="CodePilot AI",
    description="AI-powered GitHub repository analysis",
    version="1.0.0"
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# REQUEST MODELS
# ============================================================

class RepositoryRequest(BaseModel):
    github_url: str


class RepositoryQuestionRequest(BaseModel):
    repository_id: str
    question: str


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
def health_check():
    return {
        "status": "CodePilot AI backend is running"
    }


# ============================================================
# CLONE + ANALYZE REPOSITORY
# ============================================================

@app.post("/repository/clone")
def clone_repository(request: RepositoryRequest):

    github_url = request.github_url.strip()

    if not github_url:
        raise HTTPException(
            status_code=400,
            detail="GitHub URL is required."
        )

    if not github_url.startswith(
        ("https://github.com/", "http://github.com/")
    ):
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid public GitHub URL."
        )

    repository_id = str(uuid.uuid4())

    repository_path = (
        REPOSITORIES_DIR / repository_id
    )

    print("\n" + "=" * 60)
    print("STARTING REPOSITORY ANALYSIS")
    print("=" * 60)
    print("GitHub URL:", github_url)
    print("Repository ID:", repository_id)
    print("Repository path:", repository_path)

    try:

        # --------------------------------------------------------
        # STEP 1: CLONE
        # --------------------------------------------------------

        print("\n[1/4] Cloning repository...")

        result = subprocess.run(
            [
                "git",
                "clone",
                "--depth",
                "1",
                github_url,
                str(repository_path)
            ],
            capture_output=True,
            text=True
        )

        if result.returncode != 0:

            error_message = (
                result.stderr.strip()
                or result.stdout.strip()
                or "Git clone failed."
            )

            print("CLONE FAILED:")
            print(error_message)

            raise HTTPException(
                status_code=400,
                detail=error_message
            )

        print("Repository cloned successfully.")

        # --------------------------------------------------------
        # STEP 2: PARSE
        # --------------------------------------------------------

        print("\n[2/4] Parsing repository...")

        chunks = parse_repository(
            repository_path
        )

        print("Chunks found:", len(chunks))

        if not chunks:

            raise HTTPException(
                status_code=400,
                detail="Repository was cloned, but no readable source files were found."
            )

        # --------------------------------------------------------
        # STEP 3: EMBEDDINGS
        # --------------------------------------------------------

        print("\n[3/4] Creating embeddings...")

        embeddings = create_embeddings(
            chunks
        )

        print("Embeddings created:", len(embeddings))

        # --------------------------------------------------------
        # STEP 4: CHROMADB
        # --------------------------------------------------------

        print("\n[4/4] Storing in ChromaDB...")

        stored_count = store_chunks(
            repository_id,
            chunks,
            embeddings
        )

        print("Chunks stored:", stored_count)

        # --------------------------------------------------------
        # SUCCESS
        # --------------------------------------------------------

        print("\n" + "=" * 60)
        print("REPOSITORY ANALYSIS COMPLETE")
        print("=" * 60 + "\n")

        return {
            "success": True,
            "message": "Repository cloned and indexed successfully.",
            "repository_id": repository_id,
            "chunk_count": len(chunks),
            "stored_chunks": stored_count
        }

    except HTTPException:
        raise

    except Exception as error:

        print("\nREPOSITORY ANALYSIS FAILED")
        print(str(error))

        # Remove incomplete repository
        if repository_path.exists():
            shutil.rmtree(
                repository_path,
                ignore_errors=True
            )

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ============================================================
# ASK QUESTION
# ============================================================

@app.post("/repository/ask")
def ask_question(
    request: RepositoryQuestionRequest
):

    repository_id = request.repository_id.strip()
    question = request.question.strip()

    if not repository_id:
        raise HTTPException(
            status_code=400,
            detail="Repository ID is required."
        )

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question is required."
        )

    print("\n" + "=" * 60)
    print("QUESTION")
    print("=" * 60)
    print("Repository:", repository_id)
    print("Question:", question)

    try:

        result = ask_repository(
            repository_id=repository_id,
            user_question=question,
            n_results=4
        )

        print("Question answered successfully.")

        return {
            "success": True,
            "repository_id": repository_id,
            "question": question,
            "answer": result.get(
                "answer",
                "No answer generated."
            ),
            "sources": result.get(
                "sources",
                []
            )
        }

    except Exception as error:

        print("\nQUESTION FAILED")
        print(str(error))

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ============================================================
# SERVE FRONTEND
# ============================================================

@app.get("/")
def serve_frontend():

    index_file = FRONTEND_DIR / "index.html"

    if not index_file.exists():

        raise HTTPException(
            status_code=404,
            detail="Frontend index.html not found."
        )

    return FileResponse(index_file)


# ============================================================
# STATIC FILES
# ============================================================

if FRONTEND_DIR.exists():

    app.mount(
        "/frontend",
        StaticFiles(
            directory=FRONTEND_DIR
        ),
        name="frontend"
    )