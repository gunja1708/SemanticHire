def explain_candidate(candidate):

    profile = candidate["profile"]

    explanation = []

    explanation.append(
        f"Current Title: {profile['current_title']}"
    )

    explanation.append(
        f"Experience: {profile['years_of_experience']} years"
    )

    skills = []

    for skill in candidate["skills"]:
        skills.append(skill["name"])

    explanation.append(
        "Key Skills: " + ", ".join(skills[:8])
    )

    return "\n".join(explanation)