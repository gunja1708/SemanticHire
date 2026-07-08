import json
import pandas as pd

from src.pipeline import rank_candidates

# ---------------------------------------------------
# Load Candidates
# ---------------------------------------------------

candidates = []

with open("data/candidates.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        candidates.append(json.loads(line))

print(f"Loaded {len(candidates)} candidates.")

# ---------------------------------------------------
# Load JD
# ---------------------------------------------------

with open("data/jd.txt", "r", encoding="utf-8") as f:
    jd = f.read()

print("Ranking candidates...")

results = rank_candidates(candidates, jd)

print(f"Ranked {len(results)} candidates.")

# ---------------------------------------------------
# Build Submission
# ---------------------------------------------------

rows = []

for rank, report in enumerate(results[:100], start=1):

    candidate = report["candidate"]

    profile = candidate["profile"]

    role = profile.get("current_title", "")
    company = profile.get("current_company", "")

    breakdown = report["breakdown"]

    strengths = []

    if breakdown["role_match"]["score"] >= 0.75:
        strengths.append("strong role alignment")

    if breakdown["relevant_experience"]["score"] >= 0.75:
        strengths.append("significant relevant AI experience")

    if breakdown["skill_evidence"]["score"] >= 0.60:
        strengths.append("verified technical skills")

    if breakdown["impact"]["score"] >= 0.60:
        strengths.append("demonstrated measurable impact")

    if len(strengths) == 0:
        strengths.append("reasonable overall fit")

    reasoning = (
        f"{role} at {company} with "
        f"{', '.join(strengths)}."
    )

    concerns = []

    if breakdown["skill_evidence"]["score"] < 0.40:
        concerns.append("some listed skills lack supporting evidence")

    if breakdown["trajectory"]["score"] < 0.40:
        concerns.append("career progression should be discussed")

    if breakdown["tenure_stability"]["score"] < 0.50:
        concerns.append("short average tenure")

    if concerns:

        reasoning += (
            " Interview should probe "
            + ", ".join(concerns)
            + "."
        )

    rows.append(
        {
            "candidate_id": candidate["candidate_id"],
            "rank": rank,
            "score": round(report["overall_score"], 6),
            "reasoning": reasoning
        }
    )

# ---------------------------------------------------
# Save CSV
# ---------------------------------------------------

df = pd.DataFrame(rows)

df.to_csv(
    "submission.csv",
    index=False,
    encoding="utf-8"
)

print()

print("Submission saved as submission.csv")
print(df.head())
print(len(results))