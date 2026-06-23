def get_experience_score(candidate):

    title = candidate["profile"]["current_title"].lower()

    score = 0

    ai_titles = [
        "ai",
        "machine learning",
        "ml",
        "data scientist",
        "nlp",
        "llm"
    ]

    for keyword in ai_titles:
        if keyword in title:
            score += 1

    return min(score / 3, 1.0)


def get_signal_score(candidate):

    signals = candidate["redrob_signals"]

    score = 0

    if signals["verified_email"]:
        score += 0.2

    if signals["verified_phone"]:
        score += 0.2

    if signals["linkedin_connected"]:
        score += 0.1

    if signals["open_to_work_flag"]:
        score += 0.2

    score += min(
        signals["github_activity_score"] / 10,
        1
    ) * 0.3

    return min(score, 1.0)


def get_skill_match_score(candidate, jd):

    candidate_skills = set()

    for skill in candidate["skills"]:
        candidate_skills.add(
            skill["name"].lower()
        )

    jd_keywords = [
        "embeddings",
        "faiss",
        "pinecone",
        "vector search",
        "retrieval",
        "machine learning",
        "llm",
        "sentence transformers"
    ]

    matches = 0

    for keyword in jd_keywords:
        if keyword in candidate_skills:
            matches += 1

    return matches / len(jd_keywords)