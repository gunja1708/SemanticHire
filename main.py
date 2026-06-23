import json

from src.candidate_parser import candidate_to_text
from src.ranker import get_similarity_score
from src.scorer import (
    get_experience_score,
    get_signal_score,
    get_skill_match_score
)
from src.explainer import explain_candidate

# Load candidates
with open("data/sample_candidates.json", "r", encoding="utf-8") as f:
    candidates = json.load(f)

# Temporary JD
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

scores = []

# THIS IS THE LOOP I WAS TALKING ABOUT
for candidate in candidates:

    candidate_text = candidate_to_text(candidate)

    semantic_score = get_similarity_score(
        candidate_text,
        jd
    )

    experience_score = get_experience_score(
        candidate
    )

    signal_score = get_signal_score(
        candidate
    )

    skill_score = get_skill_match_score(
    candidate,
    jd
    )

    final_score = (
        0.5 * semantic_score
        + 0.2 * experience_score
        + 0.15 * signal_score
        + 0.15 * skill_score
    )

    scores.append(
        (candidate["candidate_id"], final_score)
    )

# Sort by score
scores.sort(
    key=lambda x: x[1],
    reverse=True
)

# Print Top 10
print("\nTop Candidates:\n")

for rank, (cid, score) in enumerate(scores[:10], start=1):
    print(
        f"{rank}. {cid} -> {score:.4f}"
    )

top_id = scores[0][0]

for candidate in candidates:
    if candidate["candidate_id"] == top_id:

        print("\nTOP CANDIDATE\n")

        print(candidate["profile"])

        print("\nSKILLS\n")

        print(candidate["skills"])

        print("\nSIGNALS\n")

        print(candidate["redrob_signals"])

        break

    
print("\nEXPLANATION\n")

print(
    explain_candidate(candidate)
)