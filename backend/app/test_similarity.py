from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


model = SentenceTransformer("all-MiniLM-L6-v2")


text1 = "How does the application start?"
text2 = "How does the program run?"
text3 = "What ingredients are needed to make pizza?"


vector1 = model.encode([text1])
vector2 = model.encode([text2])
vector3 = model.encode([text3])


similarity_12 = cosine_similarity(vector1, vector2)[0][0]
similarity_13 = cosine_similarity(vector1, vector3)[0][0]


print("Similarity between text 1 and text 2:", similarity_12)
print("Similarity between text 1 and text 3:", similarity_13)