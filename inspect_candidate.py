import json
from pprint import pprint

target = "CAND_0000361"

with open("data/candidates.jsonl", "r", encoding="utf-8") as f:

    for line in f:

        candidate = json.loads(line)

        if candidate["candidate_id"] == target:

            pprint(candidate["profile"])

            print("\nCAREER HISTORY\n")
            pprint(candidate["career_history"])

            print("\nSKILLS\n")
            pprint(candidate["skills"])

            break