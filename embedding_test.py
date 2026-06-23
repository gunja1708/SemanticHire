from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer("all-MiniLM-L6-v2")

job = """
Machine Learning Engineer
Python
Embeddings
Vector Databases
"""

candidate = """
Marketing Manager
SEO
Content Writing
Social Media Marketing
"""

job_emb = model.encode(job)
cand_emb = model.encode(candidate)

score = cosine_similarity(
    [job_emb],
    [cand_emb]
)

print(score)