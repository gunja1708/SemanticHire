import json

from src.pipeline import rank_candidates

# ----------------------------
# Load Candidates
# ----------------------------

candidates = []

with open("data/candidates.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        candidates.append(json.loads(line))

print(f"Loaded {len(candidates)} candidates.")

# ----------------------------
# Load JD
# ----------------------------

with open("data/jd.txt", "r", encoding="utf-8") as f:
    jd = f.read()

# ----------------------------
# Run Pipeline
# ----------------------------

results = rank_candidates(candidates, jd)

print("\nTOP 10 CANDIDATES\n")

for rank, report in enumerate(results[:10], start=1):

    candidate = report["candidate"]
    profile = candidate["profile"]

    print("=" * 90)

    print(f"Rank : {rank}")
    print(f"Candidate : {candidate['candidate_id']}")
    print(f"Role : {profile['current_title']}")
    print(f"Company : {profile['current_company']}")

    print()

    print(f"CrossEncoder Score : {report['crossencoder_score']:.3f}")
    print(f"Recruiter Score   : {report['recruiter_score']:.3f}")
    print(f"Overall Score     : {report['overall_score']:.3f}")

    print("\nRecruiter Summary")
    print(report["summary"])

    print("\nModule Breakdown")

    for module, info in report["breakdown"].items():

        print(f"\n{module}")

        print(f"Score : {info['score']:.2f}")

        for reason in info["reasons"]:
            print(" •", reason)

    print("\n")