from sentence_transformers import SentenceTransformer


# Load the embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


def create_embeddings(chunks):
    """
    Convert repository chunks into embedding vectors.
    """

    texts = [
        chunk["content"]
        for chunk in chunks
    ]

    vectors = model.encode(texts)

    return vectors.tolist()