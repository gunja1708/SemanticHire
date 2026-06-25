import json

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

matches = []

with open("data/candidates.jsonl", "r", encoding="utf-8") as f:

    for line in f:

        candidate = json.loads(line)

        text = str(candidate).lower()

        score = 0

        for keyword in keywords:
            if keyword in text:
                score += 1

        if score >= 3:
            matches.append(
                (
                    candidate["candidate_id"],
                    score
                )
            )

print("Matched Candidates:", len(matches))

print("\nTop 10:\n")

matches.sort(
    key=lambda x: x[1],
    reverse=True
)

for candidate_id, score in matches[:10]:
    print(candidate_id, score)