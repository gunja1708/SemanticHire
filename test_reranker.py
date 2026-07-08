import json

from src.pipeline import rank_candidates
from src.reranker import rerank_candidates

# Load candidates
with open("data/sample_candidates.json", "r", encoding="utf-8") as f:
    candidates = json.load(f)

# Job Description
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

# Stage 1: Fast Retrieval
ranked = rank_candidates(candidates, jd)

print("\nTop 20 Before Reranking\n")

for i, (candidate, score) in enumerate(ranked[:20], start=1):
    print(f"{i}. {candidate['candidate_id']} - {candidate['profile']['current_title']} ({score:.4f})")

# Stage 2: Rerank only the Top 20
top20 = ranked[:20]

reranked = rerank_candidates(top20, jd)

print("\n")
print("=" * 60)
print("TOP 20 AFTER RERANKING")
print("=" * 60)

for i, (candidate, score) in enumerate(reranked, start=1):
    print(f"{i}. {candidate['candidate_id']} - {candidate['profile']['current_title']} ({score:.4f})")