import json
import time

from src.candidate_parser import candidate_to_text
from src.ranker import get_similarity_score

jd = """
Senior AI Engineer

Required Skills:
Embeddings
Vector Databases
Retrieval Systems
Ranking Systems
Python
Machine Learning
"""

with open("data/candidates.jsonl", "r", encoding="utf-8") as f:

    line = next(f)

candidate = json.loads(line)

candidate_text = candidate_to_text(candidate)

start = time.time()

score = get_similarity_score(
    candidate_text,
    jd
)

end = time.time()

print("Score:", score)
print("Time:", end - start)