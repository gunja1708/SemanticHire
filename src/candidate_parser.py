def get_summary_text(candidate):

    profile = candidate["profile"]

    return f"""
Current Role:
{profile.get("current_title","")}

Headline:
{profile.get("headline","")}
"""


def get_skills_text(candidate):

    skills = []

    for skill in candidate.get("skills", []):

        skills.append(
            f"""{skill.get("name","")}
Proficiency: {skill.get("proficiency","")}
Experience: {skill.get("duration_months",0)} months"""
        )

    return "\n".join(skills)


def get_career_text(candidate):

    jobs = []

    for job in candidate.get("career_history", []):

        jobs.append(
            f"""
Role:
{job.get("title","")}

Company:
{job.get("company","")}

Duration:
{job.get("duration_months",0)} months

Work:
{job.get("description","")}
"""
        )

    return "\n".join(jobs)


def get_projects_text(candidate):

    projects = []

    for project in candidate.get("projects", []):

        projects.append(
            f"""
Project:
{project.get("title","")}

Description:
{project.get("description","")}
"""
        )

    return "\n".join(projects)


def candidate_to_text(candidate):

    return f"""
================ CURRENT ROLE ================
{get_summary_text(candidate)}

================ PROFESSIONAL EXPERIENCE ================
{get_career_text(candidate)}

================ PROJECTS ================
{get_projects_text(candidate)}

================ TECHNICAL SKILLS ================
{get_skills_text(candidate)}
"""