def get_summary_text(candidate):

    profile = candidate["profile"]

    text = f"""
    Headline:
    {profile["headline"]}

    Current Title:
    {profile["current_title"]}

    Summary:
    {profile["summary"]}
    """

    return text


def get_skills_text(candidate):

    skills = []

    for skill in candidate["skills"]:
        skills.append(skill["name"])

    return ", ".join(skills)


def get_career_text(candidate):

    text = ""

    for job in candidate["career_history"]:

        text += f"""
        Company:
        {job["company"]}

        Title:
        {job["title"]}

        Description:
        {job["description"]}
        """

    return text


def get_certification_text(candidate):

    certs = []

    for cert in candidate["certifications"]:
        certs.append(cert["name"])

    return ", ".join(certs)


def candidate_to_text(candidate):

    return f"""
    {get_summary_text(candidate)}

    Skills:
    {get_skills_text(candidate)}

    Career:
    {get_career_text(candidate)}

    Certifications:
    {get_certification_text(candidate)}
    """