def candidate_to_text(candidate):

    profile = candidate["profile"]

    headline = profile["headline"]
    title = profile["current_title"]
    summary = profile["summary"]

    skills = []

    for skill in candidate["skills"]:
        skills.append(skill["name"])

    skills_text = ", ".join(skills)

    text = f"""
    Headline: {headline}

    Current Title: {title}

    Summary:
    {summary}

    Skills:
    {skills_text}
    """

    return text