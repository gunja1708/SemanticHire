AI_SKILLS = {
    "python",
    "machine learning",
    "deep learning",
    "tensorflow",
    "pytorch",
    "langchain",
    "llm",
    "rag",
    "faiss",
    "pinecone",
    "vector search",
    "retrieval",
    "retrieval systems",
    "embeddings",
    "sentence transformers",
    "transformers",
    "huggingface",
    "nlp",
    "recommendation systems",
    "search",
    "information retrieval",
    "fine-tuning",
    "aws",
    "docker",
    "kubernetes"
}


def generate_reasoning(candidate, jd):

    profile = candidate["profile"]

    title = profile["current_title"]
    company = profile["current_company"]
    years = profile["years_of_experience"]

    summary = profile.get("summary", "").lower()

    jd = jd.lower()

    # --------------------------
    # Skills matching
    # --------------------------

    candidate_skills = [
        skill["name"]
        for skill in candidate["skills"]
    ]

    matched_skills = []

    for skill in candidate_skills:

        if skill.lower() in jd:
            matched_skills.append(skill)

    if len(matched_skills) == 0:

        for skill in candidate_skills:

            if skill.lower() in AI_SKILLS:
                matched_skills.append(skill)

    matched_skills = matched_skills[:5]

    # --------------------------
    # Experience
    # --------------------------

    if years >= 10:
        exp = "Extensive industry experience"

    elif years >= 6:
        exp = "Strong professional experience"

    elif years >= 3:
        exp = "Relevant industry experience"

    else:
        exp = "Early career candidate"

    # --------------------------
    # AI Signal
    # --------------------------

    ai_signal = ""

    if "rag" in summary:
        ai_signal += "Experience with Retrieval-Augmented Generation. "

    if "vector" in summary:
        ai_signal += "Worked with vector databases. "

    if "langchain" in summary:
        ai_signal += "Hands-on experience with LangChain. "

    if "llm" in summary:
        ai_signal += "Experience building LLM applications. "

    if ai_signal == "":
        ai_signal = (
            "Profile demonstrates a strong overall alignment "
            "with the job requirements."
        )

    # --------------------------
    # Final reasoning
    # --------------------------

    reasoning = (
        f"{title} at {company} with {years:.1f} years of experience. "
        f"{exp}. "
        f"Relevant skills include {', '.join(matched_skills)}. "
        f"{ai_signal}"
    )

    return reasoning