import json


def fast_filter(filepath, keywords, min_matches=3):

    shortlisted = []

    with open(filepath, "r", encoding="utf-8") as f:

        for line in f:

            candidate = json.loads(line)

            text = str(candidate).lower()

            score = 0

            for keyword in keywords:

                if keyword.lower() in text:
                    score += 1

            if score >= min_matches:

                shortlisted.append(candidate)

    return shortlisted