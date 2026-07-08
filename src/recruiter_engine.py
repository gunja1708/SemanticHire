"""
recruiter_engine.py

A holistic AI-recruiter scoring engine.

Design goal: score candidates the way a thoughtful human recruiter would —
not by counting keyword hits, but by weighing role fit, depth of relevant
experience, skill evidence, career trajectory, job stability, demonstrated
impact, resume consistency, and employment continuity together, with
human-readable reasoning attached to every sub-score.

Expected candidate schema (adapt field names to your dataset if they differ):

candidate = {
    "id": "cand_123",
    "profile": {
        "current_title": "...",
        "headline": "...",
        "summary": "...",
    },
    "career_history": [
        {
            "title": "...",
            "description": "...",
            "duration_months": 18,
            "start_date": "2022-01",   # optional, "YYYY-MM"
            "end_date": "2023-07",     # optional, "YYYY-MM"
        },
        ...
    ],
    "skills": [
        {
            "name": "...",
            "proficiency": "advanced" | "intermediate" | "beginner",
            "duration_months": 24,
            "endorsements": 12,
        },
        ...
    ],
}

jd = "raw job description text"
"""

import re
from datetime import datetime
from difflib import SequenceMatcher


# =====================================================================
# Utilities
# =====================================================================

def normalize(text):
    if text is None:
        return ""
    return re.sub(r"\s+", " ", str(text).lower()).strip()


# =====================================================================
# Canonical vocab (single source of truth — do not duplicate elsewhere)
# =====================================================================

CANONICAL_SKILLS = {
    "python", "sql", "machine learning", "deep learning",
    "artificial intelligence", "tensorflow", "pytorch", "keras",
    "llm", "llms", "rag", "langchain", "huggingface", "transformers",
    "embeddings", "embedding", "retrieval", "ranking", "recommendation",
    "faiss", "pinecone", "milvus", "weaviate", "qdrant",
    "vector database", "vector search", "elasticsearch", "opensearch",
    "bm25", "nlp", "computer vision", "feature engineering",
    "feature store", "mlops", "kubeflow", "bentoml", "peft", "lora",
    "spark", "pyspark", "airflow", "kafka",
}

ROLE_FAMILIES = {
    "ai": [
        "ai engineer", "artificial intelligence engineer",
        "machine learning engineer", "ml engineer",
        "deep learning engineer", "nlp engineer",
        "computer vision engineer", "recommendation systems engineer",
        "search engineer", "applied ml engineer", "ai research engineer",
        "senior ai engineer", "senior machine learning engineer",
        "ai specialist",
    ],
    "data": [
        "data scientist", "data engineer", "analytics engineer",
        "data analyst",
    ],
    "software": [
        "software engineer", "backend engineer", "platform engineer",
        "full stack engineer",
    ],
}

AI_TITLE_KEYWORDS = {
    "ai engineer", "artificial intelligence engineer",
    "machine learning engineer", "ml engineer",
    "deep learning engineer", "nlp engineer",
    "computer vision engineer", "recommendation systems engineer",
    "search engineer", "ai research engineer", "applied ml engineer",
    "senior ai engineer", "senior machine learning engineer",
}

AI_INFRA_TITLES = {
    "backend engineer", "software engineer", "platform engineer",
    "data engineer", "analytics engineer", "mlops engineer",
    "devops engineer",
}

AI_DESCRIPTION_KEYWORDS = {
    "llm", "gpt", "bert", "transformer", "rag", "fine tuning",
    "fine-tuning", "retrieval", "vector database", "vector search",
    "embedding", "embeddings", "faiss", "pinecone", "milvus",
    "machine learning", "deep learning", "computer vision", "nlp",
    "recommendation", "ranking", "tensorflow", "pytorch", "huggingface",
    "langchain", "mlops", "kubeflow", "bentoml", "feature engineering",
    "feature pipeline", "feature store", "model serving",
    "inference pipeline",
}

ENGINEERING_ACTIONS = {
    "built", "developed", "implemented", "designed", "created",
    "deployed", "optimized", "trained", "fine-tuned", "fine tuned",
    "engineered", "integrated", "automated", "evaluated", "productionized",
}

IMPACT_VERBS = {
    "increased", "decreased", "reduced", "improved", "grew", "saved",
    "boosted", "cut", "accelerated", "optimized", "scaled", "drove",
    "generated", "achieved", "streamlined",
}

QUANT_PATTERN = re.compile(
    r"\d+(\.\d+)?\s?(%|percent|x\b|million|thousand|k\b|users|requests|"
    r"ms\b|hours|days|qps|rps)"
)

SENIORITY_TIERS = [
    (0, ["intern", "trainee"]),
    (1, ["junior", "associate", "entry level", "engineer i", "sde 1",
         "sde-1", "sde1", "l1"]),
    (2, ["engineer", "developer", "scientist", "analyst", "engineer ii",
         "sde 2", "sde-2", "sde2", "l2"]),
    (3, ["senior", "sr.", "engineer iii", "sde 3", "sde-3", "sde3", "l3"]),
    (4, ["lead", "team lead", "l4"]),
    (5, ["staff", "principal", "l5"]),
    (6, ["manager", "head of", "director", "vp", "vice president", "chief", "l6"]),
]

LEADERSHIP_SIGNALS = [
    "managed a team of", "led a team of", "managed engineers",
    "led engineers", "mentored", "promoted to",
]


MATCH_STOPWORDS = {
    "and", "of", "the", "for", "with", "in", "on", "to", "a", "an",
    "engineer", "engineering", "system", "systems", "developer",
    "development", "science", "scientist", "learning", "based", "using",
    "framework", "library", "libraries", "tool", "tools", "platform",
    "model", "models",
}

# Domain synonym table: lets the matcher recognize paraphrase/abbreviation
# pairs a keyword-only checker would miss (e.g. a skill listed as "NLP"
# evidenced by resume text that only says "natural language processing").
# Matching is bidirectional at call time.
DOMAIN_ALIASES = {
    "nlp": ["natural language processing"],
    "cv": ["computer vision"],
    "ml": ["machine learning"],
    "dl": ["deep learning"],
    "llm": ["large language model", "large language models"],
    "llms": ["large language model", "large language models"],
    "rag": ["retrieval augmented generation", "retrieval-augmented generation"],
    "vector database": ["faiss", "pinecone", "milvus", "weaviate", "qdrant",
                         "vector store", "vector db"],
    "vector search": ["semantic search", "similarity search"],
    "embeddings": ["embedding", "vector representation", "semantic vectors"],
    "embedding": ["embeddings", "vector representation", "semantic vectors"],
    "sentence transformers": ["transformer embeddings", "sbert",
                               "sentence embeddings"],
    "transformers": ["transformer architecture", "attention mechanism",
                      "bert", "gpt", "transformer model"],
    "huggingface": ["hugging face"],
    "recommendation": ["recommender system", "recommendation engine",
                        "recommendation model"],
    "mlops": ["ml pipeline", "model deployment pipeline",
              "model deployment"],
}


def _stem(word):
    word = word.strip(".,()")
    for suffix in ("ing", "ies", "es", "ed", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)]
    return word


def _expand_aliases(skill_name):
    """Return {skill_name} plus any known synonyms/abbreviations, both directions."""
    variants = {skill_name}
    variants.update(DOMAIN_ALIASES.get(skill_name, []))
    for key, values in DOMAIN_ALIASES.items():
        if skill_name in values:
            variants.add(key)
    return variants


def _fuzzy_token_match(a, b, threshold=0.84):
    """Catch spelling/format near-misses (e.g. 'Pytorch' vs 'PyTorch typo')."""
    if abs(len(a) - len(b)) > 3:
        return False
    return SequenceMatcher(None, a, b).ratio() >= threshold


def skill_evidenced_in_text(skill_name, text):
    """
    Fuzzy/semantic-ish check for whether a skill is evidenced in free text.
    Tries, in order: exact substring -> domain synonym/alias match ->
    stemmed token overlap -> fuzzy spelling match. This lets "Sentence
    Transformers" be credited by "transformer embeddings", "NLP" be
    credited by "natural language processing", and "PyTorch" survive
    minor spelling variation, instead of requiring an exact phrase match.
    """
    skill_name = normalize(skill_name)
    text = normalize(text)
    if not skill_name or not text:
        return False

    for variant in _expand_aliases(skill_name):
        if variant in text:
            return True

    tokens = [t for t in re.split(r"[\s/\-]+", skill_name) if t]
    meaningful = [t for t in tokens if len(t) >= 4 and t not in MATCH_STOPWORDS]
    if not meaningful:
        meaningful = tokens

    text_words = [w for w in re.split(r"[\s/\-]+", text) if w]
    text_stems = {_stem(w) for w in text_words}

    for tok in meaningful:
        tok_stem = _stem(tok)
        if tok_stem in text_stems:
            return True
        if any(tok_stem in w or w in tok_stem for w in text_stems if len(w) >= 4):
            return True
        if any(_fuzzy_token_match(tok_stem, w) for w in text_stems if len(w) >= 4):
            return True

    return False


# =====================================================================
# JD parsing
# =====================================================================

def extract_required_skills(jd):
    jd_norm = normalize(jd)
    return {skill for skill in CANONICAL_SKILLS if skill in jd_norm}


# =====================================================================
# 1. Role match — does the title history align with this role family?
# =====================================================================

def get_role_match_score(candidate, jd):
    profile = candidate.get("profile", {})
    current_title = normalize(profile.get("current_title", ""))
    history_titles = [normalize(job.get("title", ""))
                       for job in candidate.get("career_history", [])]
    all_titles = [current_title] + history_titles

    score = 0.0
    reasons = set()

    for title in all_titles:
        if any(role in title for role in ROLE_FAMILIES["ai"]):
            score = max(score, 1.0)
            reasons.add(f"Held AI-focused role: {title.title()}.")

    if score == 0:
        for title in all_titles:
            if any(role in title for role in ROLE_FAMILIES["data"]):
                score = max(score, 0.75)
                reasons.add(f"Relevant data role: {title.title()}.")

    if score == 0:
        for title in all_titles:
            if any(role in title for role in ROLE_FAMILIES["software"]):
                score = max(score, 0.55)
                reasons.add(f"Transferable software role: {title.title()}.")

    summary = normalize(profile.get("summary", ""))
    ai_words = ["machine learning", "deep learning", "ai", "llm", "rag",
                "retrieval", "recommendation", "nlp", "computer vision"]
    evidence = sum(word in summary for word in ai_words)
    if evidence >= 3:
        score += 0.10
        reasons.add("Profile summary demonstrates strong AI interest.")

    score = min(score, 1.0)
    if not reasons:
        reasons.add("Current role has limited alignment with the target position.")

    return score, list(reasons)


# =====================================================================
# 2. Relevant experience — JD-aware, weights depth over duty-listing
# =====================================================================

def _count_ai_evidence_sentences(description):
    """
    Count sentences where an AI/ML keyword and an engineering action verb
    co-occur. This is stricter than checking whether both sets of keywords
    appear anywhere in the description: a resume that lists "familiar with
    machine learning, deep learning, NLP" in one sentence and "developed
    REST APIs" in another has ai_hits and action_hits but zero genuine
    co-occurrence — that's buzzword-adjacency, not AI engineering work.
    """
    sentences = re.split(r"(?<=[.!?])\s+|\n+", description)
    count = 0
    for sentence in sentences:
        has_ai_kw = any(kw in sentence for kw in AI_DESCRIPTION_KEYWORDS)
        has_action = any(a in sentence for a in ENGINEERING_ACTIONS)
        if has_ai_kw and has_action:
            count += 1
    return count


def get_relevant_experience_score(candidate, jd):
    required_skills = extract_required_skills(jd)
    total_ai_months = 0
    explanations = []

    for job in candidate.get("career_history", []):
        title = normalize(job.get("title", ""))
        description = normalize(job.get("description", ""))
        months = job.get("duration_months", 0)

        title_score = 0.0
        if any(role in title for role in AI_TITLE_KEYWORDS):
            title_score = 1.0
        elif any(role in title for role in AI_INFRA_TITLES):
            title_score = 0.60

        ai_evidence_sentences = _count_ai_evidence_sentences(description)
        jd_overlap = sum(skill in description for skill in required_skills)

        contribution = 0.0

        if title_score == 1.0:
            # Title itself is a strong, verifiable signal (job title, not a
            # self-description), so full duration counts regardless of how
            # the description is phrased.
            contribution = months
            explanations.append(f"{job.get('title')} ({months} months) - Core AI role.")
        elif title_score == 0.60:
            # Adjacent title (e.g. Backend/Platform Engineer): require actual
            # evidence of AI-specific engineering work, not just AI keywords
            # floating anywhere in the description.
            if ai_evidence_sentences >= 2:
                contribution = months * 0.60
                explanations.append(
                    f"{job.get('title')} ({months} months) - Built AI infrastructure "
                    "(AI work and engineering actions co-occur in the description)."
                )
            elif ai_evidence_sentences == 1:
                contribution = months * 0.35
                explanations.append(
                    f"{job.get('title')} ({months} months) - Some direct evidence of AI-related engineering work."
                )
            else:
                explanations.append(
                    f"{job.get('title')} ({months} months) - AI terms appear in the description but "
                    "not tied to any concrete engineering action; not counted as AI experience."
                )
        else:
            # Unrelated title: the bar is highest here, since role and title
            # give no supporting signal at all. AI keywords alone — even
            # several of them — never count without demonstrated engineering
            # work directly tied to them.
            if ai_evidence_sentences >= 2:
                contribution = months * 0.25
                explanations.append(
                    f"{job.get('title')} ({months} months) - Significant AI project work despite "
                    "an unrelated title."
                )
            elif ai_evidence_sentences == 1:
                contribution = months * 0.10
                explanations.append(
                    f"{job.get('title')} ({months} months) - Limited, weakly-evidenced AI project work."
                )
            else:
                explanations.append(
                    f"{job.get('title')} ({months} months) - Mentions AI/ML terminology but with no "
                    "concrete engineering work behind it; not counted as AI experience."
                )

        if jd_overlap > 0 and contribution > 0:
            contribution *= 1.10
            explanations.append(
                f"  -> directly overlaps with {jd_overlap} specific requirement(s) from this JD."
            )

        total_ai_months += contribution

    score = min(total_ai_months / 36.0, 1.0)

    if total_ai_months == 0:
        explanations.append("No meaningful professional AI experience identified.")
    else:
        explanations.insert(0, f"Estimated relevant AI experience: {int(total_ai_months)} months.")

    return score, explanations


# =====================================================================
# 3. Skill evidence — proficiency/tenure/endorsement-weighted, JD-scoped
# =====================================================================

def get_skill_evidence_score(candidate, jd):
    required_skills = extract_required_skills(jd)
    profile = candidate.get("profile", {})
    summary = normalize(profile.get("summary", ""))
    headline = normalize(profile.get("headline", ""))

    career_text = " ".join(
        normalize(job.get("description", ""))
        for job in candidate.get("career_history", [])
    )
    # Also check a "projects" section if the dataset provides one — personal/
    # academic projects are legitimate evidence of a skill even without paid
    # work experience behind it.
    projects_text = " ".join(
        normalize(p.get("description", ""))
        for p in candidate.get("projects", [])
    )
    work_evidence_text = career_text + " " + projects_text

    explanations = []
    total_score = 0.0
    matched_skills = 0
    unverified = []

    for skill in candidate.get("skills", []):
        skill_name = normalize(skill.get("name", ""))

        matched = any(
            req in skill_name or skill_name in req
            for req in required_skills
        )
        if not matched:
            continue

        matched_skills += 1
        proficiency = normalize(skill.get("proficiency", ""))
        months = skill.get("duration_months", 0)
        endorsements = skill.get("endorsements", 0)

        # GATE: a skill only scores meaningfully if it shows up in actual
        # work or project descriptions, not just self-reported list metadata
        # (proficiency/months/endorsements). Self-declared-only skills are a
        # classic resume-inflation pattern and get a minimal floor score
        # instead of full credit.
        has_work_evidence = skill_evidenced_in_text(skill_name, work_evidence_text)

        if not has_work_evidence:
            total_score += 0.05
            unverified.append(skill.get("name"))
            continue

        score = 0.30  # base credit for having real work/project evidence at all

        if proficiency == "advanced":
            score += 0.25
        elif proficiency == "intermediate":
            score += 0.15
        elif proficiency == "beginner":
            score += 0.08

        if months >= 60:
            score += 0.25
        elif months >= 36:
            score += 0.20
        elif months >= 24:
            score += 0.14
        elif months >= 12:
            score += 0.08
        elif months > 0:
            score += 0.03

        if endorsements >= 50:
            score += 0.08
        elif endorsements >= 25:
            score += 0.05
        elif endorsements >= 10:
            score += 0.03

        if skill_evidenced_in_text(skill_name, summary):
            score += 0.05
        if skill_evidenced_in_text(skill_name, headline):
            score += 0.02

        score = min(score, 1.0)
        total_score += score
        explanations.append(
            f"{skill.get('name')} ({months} months, {proficiency}) — evidenced in work/project history."
        )

    if matched_skills == 0:
        return 0.0, ["No strong evidence of required skills."]

    final_score = total_score / matched_skills
    verified_count = matched_skills - len(unverified)
    explanations.insert(
        0,
        f"Matched {matched_skills} required skill(s); {verified_count} evidenced in actual work/project history.",
    )
    if unverified:
        shown = [s for s in unverified if s][:5]
        suffix = "..." if len(unverified) > 5 else ""
        explanations.append(
            f"Listed but not evidenced in any job or project description — treated as "
            f"unverified, not scored: {', '.join(shown)}{suffix}."
        )
    return final_score, explanations


# =====================================================================
# 4. Career trajectory — is seniority increasing, flat, or dropping?
# =====================================================================

def _infer_seniority(title, description=""):
    title_n = normalize(title)
    level = None
    for tier, keywords in SENIORITY_TIERS:
        if any(kw in title_n for kw in keywords):
            level = tier if level is None else max(level, tier)
    if level is None:
        level = 2  # unknown title -> assume mid

    desc_n = normalize(description)
    if any(sig in desc_n for sig in LEADERSHIP_SIGNALS):
        level = min(level + 1, 6)

    return level


def get_trajectory_score(candidate):
    career = candidate.get("career_history", [])
    if len(career) < 2:
        return 0.5, ["Insufficient job history to evaluate trajectory."]

    if all(job.get("start_date") for job in career):
        ordered = sorted(career, key=lambda j: j["start_date"])
    else:
        # assume input is most-recent-first, as is typical for resumes
        ordered = list(reversed(career))

    levels = [_infer_seniority(job.get("title", ""), job.get("description", ""))
              for job in ordered]
    transitions = len(levels) - 1
    increases = sum(1 for a, b in zip(levels, levels[1:]) if b > a)
    decreases = sum(1 for a, b in zip(levels, levels[1:]) if b < a)

    explanations = []
    if increases >= decreases and increases > 0:
        score = 0.6 + 0.4 * (increases / transitions)
        explanations.append(
            f"Career shows upward seniority progression across {increases} of {transitions} transition(s)."
        )
    elif decreases > increases:
        score = max(0.2, 0.5 - 0.15 * decreases)
        explanations.append(
            f"Career shows {decreases} step(s) down in seniority — this can reflect a deliberate "
            "industry pivot, relocation, or return from a break rather than a red flag; worth asking about."
        )
    else:
        score = 0.45
        explanations.append("Career trajectory is largely flat across roles.")

    return min(score, 1.0), explanations


# =====================================================================
# 5. Tenure & stability
# =====================================================================

def get_tenure_stability_score(candidate):
    career = candidate.get("career_history", [])
    if not career:
        return 0.5, ["No career history to evaluate."]

    durations = [job.get("duration_months", 0) for job in career]
    avg = sum(durations) / len(durations)
    short_stints = sum(1 for d in durations if d < 12)

    explanations = []
    if avg >= 30:
        score = 1.0
        explanations.append(f"Average tenure of {avg:.0f} months suggests strong stability.")
    elif avg >= 18:
        score = 0.75
        explanations.append(f"Average tenure of {avg:.0f} months is reasonably stable.")
    elif avg >= 12:
        score = 0.55
        explanations.append(f"Average tenure of {avg:.0f} months is on the shorter side.")
    else:
        score = 0.35
        explanations.append(f"Average tenure of {avg:.0f} months indicates frequent job changes.")

    if short_stints >= 2:
        score = max(0.2, score - 0.15 * short_stints)
        explanations.append(
            f"{short_stints} role(s) lasted under a year — worth a closer look, though this can also "
            "reflect layoffs, contract work, or acquisitions rather than candidate risk."
        )

    return min(score, 1.0), explanations


# =====================================================================
# 6. Demonstrated impact — quantified results vs. duty-listing
# =====================================================================

def get_impact_score(candidate):
    career = candidate.get("career_history", [])
    if not career:
        return 0.0, ["No career history available."]

    # Many strong engineers write resumes without numbers. Quantified outcomes
    # are the strongest signal, but hands-on engineering-action language
    # (built/implemented/developed/deployed/optimized) is real, positive
    # signal too and should not be treated as near-worthless.
    ACTION_SIGNAL_VERBS = IMPACT_VERBS | ENGINEERING_ACTIONS

    total_jobs = len(career)
    jobs_with_metrics = 0
    jobs_with_verbs = 0
    explanations = []

    for job in career:
        desc = normalize(job.get("description", ""))
        has_metric = bool(QUANT_PATTERN.search(desc))
        has_verb = any(v in desc for v in ACTION_SIGNAL_VERBS)
        if has_metric:
            jobs_with_metrics += 1
        if has_verb:
            jobs_with_verbs += 1
        if has_metric and has_verb:
            explanations.append(f"{job.get('title')}: describes quantified impact.")

    metric_ratio = jobs_with_metrics / total_jobs
    verb_ratio = jobs_with_verbs / total_jobs
    score = 0.45 * metric_ratio + 0.55 * verb_ratio

    if jobs_with_metrics == 0 and jobs_with_verbs == 0:
        explanations.insert(
            0,
            "No quantified outcomes or engineering-action language found — resume reads "
            "as duty-based rather than results-based.",
        )
    elif jobs_with_metrics == 0:
        explanations.insert(
            0,
            f"{jobs_with_verbs} of {total_jobs} role(s) show hands-on engineering work "
            "(built/developed/deployed/optimized language), though outcomes aren't "
            "quantified — a credible signal, just weaker than measured impact.",
        )
    else:
        explanations.insert(0, f"{jobs_with_metrics} of {total_jobs} role(s) include quantified impact.")

    return min(score, 1.0), explanations


# =====================================================================
# 7. Consistency — do claimed skills show up anywhere in lived experience?
# =====================================================================

def get_consistency_score(candidate):
    skills = candidate.get("skills", [])
    if not skills:
        return 0.5, ["No skills listed to verify."]

    career_text = " ".join(
        normalize(job.get("description", ""))
        for job in candidate.get("career_history", [])
    )
    summary = normalize(candidate.get("profile", {}).get("summary", ""))
    full_text = career_text + " " + summary

    evidenced = 0
    unevidenced = []
    for skill in skills:
        name = skill.get("name", "")
        if name and skill_evidenced_in_text(name, full_text):
            evidenced += 1
        else:
            unevidenced.append(skill.get("name"))

    ratio = evidenced / len(skills)
    explanations = []
    if ratio >= 0.7:
        score = 1.0
        explanations.append(f"{evidenced}/{len(skills)} listed skills are backed by work history — strong consistency.")
    elif ratio >= 0.4:
        score = 0.65
        explanations.append(f"{evidenced}/{len(skills)} listed skills are backed by work history — some claims lack supporting evidence.")
    else:
        score = 0.35
        explanations.append(f"Only {evidenced}/{len(skills)} listed skills are evidenced in work history — possible resume inflation.")

    if unevidenced:
        shown = [s for s in unevidenced if s][:5]
        if shown:
            suffix = "..." if len(unevidenced) > 5 else ""
            explanations.append(f"Skills without clear evidence: {', '.join(shown)}{suffix}.")

    return score, explanations


# =====================================================================
# 8. Employment gaps
# =====================================================================

def _parse_date(d):
    for fmt in ("%Y-%m", "%Y-%m-%d"):
        try:
            return datetime.strptime(d, fmt)
        except (ValueError, TypeError):
            continue
    return None


def get_employment_gap_score(candidate):
    career = candidate.get("career_history", [])
    dated_jobs = [j for j in career if j.get("start_date") and j.get("end_date")]

    if len(dated_jobs) < 2:
        return 0.7, ["Insufficient date information to evaluate employment gaps."]

    ordered = sorted(dated_jobs, key=lambda j: _parse_date(j["start_date"]) or datetime.min)

    gaps = []
    for prev, curr in zip(ordered, ordered[1:]):
        end = _parse_date(prev["end_date"])
        start = _parse_date(curr["start_date"])
        if end and start:
            gap_months = (start.year - end.year) * 12 + (start.month - end.month)
            if gap_months >= 3:
                gaps.append((prev.get("title"), curr.get("title"), gap_months))

    explanations = []
    if not gaps:
        score = 1.0
        explanations.append("No significant employment gaps detected.")
    else:
        total_gap = sum(g[2] for g in gaps)
        score = max(0.3, 1.0 - 0.08 * len(gaps) - 0.01 * total_gap)
        for prev, curr, months in gaps:
            explanations.append(
                f"{months}-month gap between {prev} and {curr} — may warrant a follow-up "
                "question rather than an automatic penalty."
            )

    return min(max(score, 0.0), 1.0), explanations


# =====================================================================
# Aggregator
# =====================================================================

WEIGHTS = {
    "role_match": 0.30,
    "relevant_experience": 0.25,
    "skill_evidence": 0.20,
    "impact": 0.10,
    "trajectory": 0.05,
    "tenure_stability": 0.05,
    "consistency": 0.03,
    "employment_gaps": 0.02,
}
# "Can this person do the job?" (role_match + relevant_experience + skill_evidence
# = 0.75 combined) is asked first and dominates the score. Trajectory, stability,
# consistency, and gaps refine the ranking among people who can already do the
# job — they should never be able to lift someone with near-zero role/skill fit
# (e.g. an HR Manager) into serious contention on their own.

LABELS = {
    "role_match": "role alignment",
    "relevant_experience": "relevant experience",
    "skill_evidence": "skill depth",
    "trajectory": "career growth",
    "tenure_stability": "job stability",
    "impact": "demonstrated impact",
    "consistency": "resume consistency",
    "employment_gaps": "employment continuity",
}


def score_candidate(candidate, jd):
    results = {
        "role_match": get_role_match_score(candidate, jd),
        "relevant_experience": get_relevant_experience_score(candidate, jd),
        "skill_evidence": get_skill_evidence_score(candidate, jd),
        "trajectory": get_trajectory_score(candidate),
        "tenure_stability": get_tenure_stability_score(candidate),
        "impact": get_impact_score(candidate),
        "consistency": get_consistency_score(candidate),
        "employment_gaps": get_employment_gap_score(candidate),
    }

    role = results["role_match"][0]
    experience = results["relevant_experience"][0]
    skills = results["skill_evidence"][0]

    eligibility = (
    0.45 * role +
    0.35 * experience +
    0.20 * skills
    )

# Hard gate
    if eligibility < 0.30:

       final_score = eligibility * 0.20

    else:

        final_score = sum(
        WEIGHTS[k] * results[k][0]
        for k in WEIGHTS
    )
    breakdown = {
        k: {
            "score": round(results[k][0], 3),
            "weight": WEIGHTS[k],
            "reasons": results[k][1]
        }
        for k in results
    }

    summary = _build_recruiter_summary(results, final_score)

    return {
        "candidate_id": candidate.get("id") or candidate.get("profile", {}).get("current_title"),
        "final_score": round(final_score, 3),
        "breakdown": breakdown,
        "summary": summary,
    }


def _build_recruiter_summary(results, final_score):
    strengths = [k for k, (s, _) in results.items() if s >= 0.75]
    concerns = [k for k, (s, _) in results.items() if s <= 0.4]

    lines = []
    if final_score >= 0.75:
        lines.append("Strong candidate overall.")
    elif final_score >= 0.55:
        lines.append("Reasonable candidate with some gaps worth probing.")
    else:
        lines.append("Weak alignment with this role as written.")

    if strengths:
        lines.append("Strengths: " + ", ".join(LABELS[s] for s in strengths) + ".")
    if concerns:
        lines.append("Areas to probe in interview: " + ", ".join(LABELS[c] for c in concerns) + ".")

    return " ".join(lines)


def rank_candidates(candidates, jd):
    """Score a list of candidates against a JD and return them best-first."""
    scored = [score_candidate(c, jd) for c in candidates]
    return sorted(scored, key=lambda r: r["final_score"], reverse=True)