from sentence_transformers import CrossEncoder
import numpy as np

model = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)


def build_candidate_text(candidate):

    profile = candidate["profile"]

    parts = []

    parts.append(f"Current Role: {profile.get('current_title','')}")
    parts.append(f"Headline: {profile.get('headline','')}")
    parts.append(f"Summary: {profile.get('summary','')}")

    parts.append("\nCareer History:")

    for job in candidate.get("career_history", []):

        parts.append(
            f"""
Role: {job.get('title','')}
Duration: {job.get('duration_months',0)} months
Description:
{job.get('description','')}
"""
        )

    parts.append("\nSkills:")

    for skill in candidate.get("skills", []):

        parts.append(
            f"{skill.get('name','')} "
            f"{skill.get('proficiency','')} "
            f"{skill.get('duration_months',0)} months"
        )

    return "\n".join(parts)


def rerank_candidates(candidates, jd):

    pairs = []

    for candidate, semantic_score in candidates:

        pairs.append(
            (
                jd,
                build_candidate_text(candidate)
            )
        )

    scores = model.predict(
        pairs,
        show_progress_bar=True
    )

    scores = np.array(scores)

    mn = scores.min()
    mx = scores.max()

    if mx - mn < 1e-8:
        normalized = np.ones_like(scores)
    else:
        normalized = (scores - mn) / (mx - mn)

    results = []

    for i, (candidate, semantic_score) in enumerate(candidates):

        final_score = (
            0.6 * normalized[i] +
            0.4 * semantic_score
        )

        results.append(
            (
                candidate,
                float(final_score)
            )
        )

    results.sort(
        key=lambda x: x[1],
        reverse=True
    )

    return results