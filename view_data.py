import json

with open("data/sample_candidates.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print(type(data))
print("Total candidates:", len(data))
print(data[0])