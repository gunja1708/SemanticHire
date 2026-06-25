from src.retriever import fast_filter
from src.pipeline import rank_candidates

# Temporary Job Description
jd = """
Senior AI Engineer

Required Skills:
Embeddings
Vector Databases
Retrieval Systems
Ranking Systems
Python
Machine Learning

Preferred:
LLMs
Fine-tuning
Production ML Systems
"""

keywords = [
    "machine learning",
    "embeddings",
    "faiss",
    "pinecone",
    "llm",
    "nlp",
    "retrieval",
    "ranking"
]

print("Finding candidates...")

candidates = fast_filter(
    "data/candidates.jsonl",
    keywords
)

print("Candidates Found:", len(candidates))

# VERY IMPORTANT:
# Only test on the first 20 candidates
candidates = candidates[:20]

print("Ranking candidates...")

ranked = rank_candidates(
    candidates,
    jd
)

print("\nTop Candidates:\n")

for i, (candidate, score) in enumerate(ranked, start=1):

    print(
        f"{i}. {candidate['candidate_id']} -> {score:.4f}"
    )

    print(candidate["profile"]["current_title"])
    print("-" * 40)