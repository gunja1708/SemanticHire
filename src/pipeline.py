from src.candidate_parser import candidate_to_text
from src.ranker import (
    get_embedding,
    get_similarity_score
)
from src.scorer import (
    get_experience_score,
    get_signal_score,
    get_skill_match_score,
    get_career_history_score
)
from src.recruiter_reasoning import (
    get_trajectory_score,
    get_recency_score,
    get_context_score
)


def rank_candidates(candidates, jd):

    scores = []

    # Generate JD embedding ONLY ONCE
    jd_embedding = get_embedding(jd)

    for candidate in candidates:

        # Convert candidate profile into text
        candidate_text = candidate_to_text(candidate)

        # Generate candidate embedding
        candidate_embedding = get_embedding(candidate_text)

        # Semantic similarity
        semantic_score = get_similarity_score(
            candidate_embedding,
            jd_embedding
        )

        # Other scores
        experience_score = get_experience_score(candidate)

        signal_score = get_signal_score(candidate)
        career_score = get_career_history_score(candidate)

        skill_score = get_skill_match_score(
            candidate,
            jd
        )

        # Final hybrid score
        final_score = (
            0.40 * semantic_score
            + 0.20 * skill_score
            + 0.20 * career_score
            + 0.10 * signal_score
            + 0.10 * experience_score
        )

        scores.append(
            (
                candidate,
                final_score
            )
        )

    # Sort candidates by score (highest first)
    scores.sort(
        key=lambda x: x[1],
        reverse=True
    )

    return scores