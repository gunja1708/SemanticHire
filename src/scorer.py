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

    total_score = 0

    for skill in candidate["skills"]:

        skill_name = skill["name"].lower()

        if skill_name in jd_keywords:

            # Base score for matching skill
            skill_score = 1

            # Proficiency bonus
            proficiency = skill["proficiency"].lower()

            if proficiency == "expert":
                skill_score += 1.0

            elif proficiency == "advanced":
                skill_score += 0.7

            elif proficiency == "intermediate":
                skill_score += 0.4

            else:
                skill_score += 0.1

            # Experience bonus
            skill_score += min(
                skill["duration_months"] / 60,
                1
            )

            # Endorsement bonus
            skill_score += min(
                skill["endorsements"] / 100,
                1
            )

            total_score += skill_score

    return total_score / len(jd_keywords)

def get_career_history_score(candidate):

    ai_keywords = [
        "machine learning",
        "deep learning",
        "llm",
        "rag",
        "langchain",
        "embeddings",
        "vector",
        "retrieval",
        "recommendation",
        "nlp",
        "transformer",
        "fine-tuning",
        "faiss",
        "pinecone",
        "hugging face",
        "mlflow",
        "airflow",
        "feature engineering"
    ]

    score = 0

    for job in candidate["career_history"]:

        text = (
            job["title"] + " " +
            job["description"]
        ).lower()

        for keyword in ai_keywords:

            if keyword in text:
                score += 1

    return min(score / 10, 1.0)