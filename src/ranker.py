from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer("all-MiniLM-L6-v2")

def get_similarity_score(candidate_text, jd_text):

    candidate_embedding = model.encode(candidate_text)

    jd_embedding = model.encode(jd_text)

    score = cosine_similarity(
        [candidate_embedding],
        [jd_embedding]
    )[0][0]

    return score