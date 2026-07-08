import pickle

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer("all-MiniLM-L6-v2")

# Load candidate embeddings once
with open("candidate_embeddings.pkl", "rb") as f:
    candidate_embeddings = pickle.load(f)


def get_embedding(text):
    return model.encode(text)


def get_similarity_score(candidate_id, jd_embedding):

    candidate_embedding = candidate_embeddings[candidate_id]

    return cosine_similarity(
        [candidate_embedding],
        [jd_embedding]
    )[0][0]