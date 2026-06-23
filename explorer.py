import json

with open("data/sample_candidates.json", "r", encoding="utf-8") as f:
    candidates = json.load(f)

for candidate in candidates:

    print("=" * 50)

    print(candidate["candidate_id"])

    print(candidate["profile"]["current_title"])

    print(candidate["profile"]["headline"])

    print("=" * 50)

    print()