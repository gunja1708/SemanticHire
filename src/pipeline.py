from src.ranker import get_embedding
from src.retriever import retrieve
from src.reranker import rerank_candidates
from src.recruiter_engine import score_candidate


def rank_candidates(
    candidates,
    jd,
    top_k_retrieve=100000,   # retrieve all embedded candidates
    top_k_rerank= 500       # rerank only the top 500
):

    # -------------------------------------------------------
    # Step 1 : Encode Job Description
    # -------------------------------------------------------

    jd_embedding = get_embedding(jd)

    # -------------------------------------------------------
    # Step 2 : FAISS Retrieval
    # -------------------------------------------------------

    retrieved = retrieve(
        jd_embedding,
        top_k=top_k_retrieve
    )

    candidate_map = {
        candidate["candidate_id"]: candidate
        for candidate in candidates
    }

    retrieved_candidates = []

    for candidate_id, semantic_score in retrieved:

        if candidate_id not in candidate_map:
            continue

        retrieved_candidates.append(
            (
                candidate_map[candidate_id],
                float(semantic_score)
            )
        )

    print(f"Retrieved {len(retrieved_candidates)} candidates")

    # -------------------------------------------------------
    # Step 3 : CrossEncoder Reranking
    # -------------------------------------------------------

    reranked = rerank_candidates(
        retrieved_candidates,
        jd
    )

    reranked = reranked[:top_k_rerank]

    print(f"Reranked Top {len(reranked)} candidates")

    # -------------------------------------------------------
    # Step 4 : Recruiter Engine
    # -------------------------------------------------------

    final_results = []

    for candidate, ce_score in reranked:

        report = score_candidate(
            candidate,
            jd
        )

        recruiter_score = report["final_score"]

        overall_score = (
            0.75 * recruiter_score +
            0.25 * ce_score
        )

        report["candidate"] = candidate

        report["crossencoder_score"] = round(float(ce_score), 4)

        report["recruiter_score"] = round(float(recruiter_score), 4)

        report["overall_score"] = round(float(overall_score), 4)

        final_results.append(report)

    # -------------------------------------------------------
    # Step 5 : Final Ranking
    # -------------------------------------------------------

    final_results.sort(
        key=lambda x: (
            x["overall_score"],
            x["recruiter_score"],
            x["crossencoder_score"]
        ),
        reverse=True
    )

    print(f"Final Ranked Candidates : {len(final_results)}")

    return final_results