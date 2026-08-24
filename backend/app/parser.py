from pathlib import Path


CODE_EXTENSIONS = {".py", ".js", ".ts", ".java", ".md", ".json"}

SKIP_FOLDERS = {".git", "node_modules", "venv", "build", "dist"}

CHUNK_SIZE = 250


def should_read(file_path):
    return file_path.suffix.lower() in CODE_EXTENSIONS


def chunk_text(text, chunk_size=CHUNK_SIZE):
    lines = text.splitlines()

    chunks = []

    for start in range(0, len(lines), chunk_size):
        chunk = "\n".join(lines[start:start + chunk_size])

        if chunk.strip():
            chunks.append(chunk)

    return chunks


def parse_repository(repository_path):
    repository_path = Path(repository_path)

    code_chunks = []

    for file_path in repository_path.rglob("*"):

        if not file_path.is_file():
            continue

        if any(folder in SKIP_FOLDERS for folder in file_path.parts):
            continue

        if not should_read(file_path):
            continue

        try:
            text = file_path.read_text(
                encoding="utf-8",
                errors="ignore"
            )

            chunks = chunk_text(text)

            for index, chunk in enumerate(chunks):

                code_chunks.append({
                    "file": str(file_path.relative_to(repository_path)),
                    "chunk_index": index,
                    "content": chunk
                })

        except Exception:
            continue

    return code_chunks