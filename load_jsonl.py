import json

count = 0

with open("data/candidates.jsonl", "r", encoding="utf-8") as f:

    for line in f:
        candidate = json.loads(line)
        count += 1

print("Total Candidates:", count)