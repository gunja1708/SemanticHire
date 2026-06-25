from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer("all-MiniLM-L6-v2")


def get_embedding(text):
    return model.encode(text)


def get_similarity_score(embedding1, embedding2):

    return cosine_similarity(
        [embedding1],
        [embedding2]
    )[0][0]


def get_section_similarity(section_text, jd_embedding):

    section_embedding = get_embedding(section_text)

    return get_similarity_score(
        section_embedding,
        jd_embedding
    )