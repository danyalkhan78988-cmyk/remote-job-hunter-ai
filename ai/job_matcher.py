
"""
Remote Job Hunter AI
Improved job matching engine for Saboor Khan.
"""

import re

from ai.profile import CANDIDATE_PROFILE
from job_search.collect_jobs import collect_jobs


# --------------------------------------------------
# 1. TEXT NORMALIZATION
# --------------------------------------------------

def clean_text(text):
    """Remove HTML and normalize text for matching."""

    text = re.sub(r"<[^>]+>", " ", str(text))
    text = re.sub(r"&nbsp;|&#39;|&amp;", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.lower().strip()


# --------------------------------------------------
# 2. RELATED JOB TITLE GROUPS
# --------------------------------------------------

ROLE_GROUPS = {
    "executive_administration": [
        "executive assistant",
        "senior executive assistant",
        "executive secretary",
        "administrative assistant",
        "senior administrative assistant",
        "administrative officer",
        "office assistant",
        "office administrator",
        "office coordinator",
        "virtual assistant",
        "personal assistant",
        "remote office assistant",
        "administrative coordinator",
    ],

    "human_resources": [
        "hr assistant",
        "human resources assistant",
        "hr coordinator",
        "hr administrator",
        "hr operations",
        "people operations",
        "people coordinator",
        "people administrator",
        "employee experience coordinator",
        "personnel assistant",
        "human resources coordinator",
    ],

    "recruitment": [
        "recruitment coordinator",
        "recruitment assistant",
        "talent acquisition coordinator",
        "talent acquisition assistant",
        "recruiting coordinator",
        "recruiting assistant",
        "onboarding specialist",
        "onboarding coordinator",
        "candidate coordinator",
    ],

    "data_entry": [
        "data entry specialist",
        "data entry operator",
        "data entry clerk",
        "data entry assistant",
        "data management assistant",
        "data administrator",
        "records assistant",
        "records administrator",
        "document controller",
    ],

    "operations": [
        "operations assistant",
        "operations coordinator",
        "operations administrator",
        "business operations assistant",
        "business support assistant",
        "business support coordinator",
        "project assistant",
        "project administrator",
        "project coordinator",
        "administrative operations",
    ],
}


# --------------------------------------------------
# 3. SKILL MATCHING
# --------------------------------------------------

def find_matches(text, keywords):
    """Find unique keywords present in the job text."""

    matches = []

    for keyword in keywords:
        normalized = clean_text(keyword)

        if normalized and normalized in text:
            matches.append(keyword)

    return list(dict.fromkeys(matches))


def get_candidate_experience_skills():
    skills = []

    for experience in CANDIDATE_PROFILE["experience"]:
        skills.extend(experience.get("skills", []))

    return list(dict.fromkeys(skills))


# --------------------------------------------------
# 4. JOB TITLE RELEVANCE
# --------------------------------------------------

def assess_role(title):
    """Identify whether a vacancy matches candidate career paths."""

    title = clean_text(title)
    matched_groups = []

    for group, titles in ROLE_GROUPS.items():

        if any(role in title for role in titles):
            matched_groups.append(group)

    if matched_groups:
        return True, matched_groups

    # Additional closely related administrative titles.
    related_terms = [
        "office management",
        "administrative support",
        "hr operations",
        "people operations",
        "recruitment",
        "talent acquisition",
        "data entry",
        "records management",
        "business support",
        "operations support",
    ]

    if any(term in title for term in related_terms):
        return True, ["related_administration"]

    return False, []


# --------------------------------------------------
# 5. LOCATION AND COUNTRY ELIGIBILITY
# --------------------------------------------------

def assess_location(location, description):
    """Estimate location suitability. Employer confirmation is required."""

    location_text = clean_text(location + " " + description)

    restricted_terms = [
        "us residents only",
        "usa residents only",
        "united states residents only",
        "must reside in the united states",
        "must be located in the united states",
        "uk residents only",
        "must reside in the uk",
        "canada residents only",
    ]

    if any(term in location_text for term in restricted_terms):
        return 0, "Restricted location - verify before applying"

    worldwide_terms = [
        "worldwide",
        "work from anywhere",
        "anywhere in the world",
        "all countries",
        "global remote",
    ]

    pakistan_terms = [
        "pakistan",
        "pakistani applicants",
    ]

    if any(term in location_text for term in pakistan_terms):
        return 10, "Pakistan mentioned - verify employer eligibility"

    if any(term in location_text for term in worldwide_terms):
        return 10, "Worldwide opportunity - verify country eligibility"

    if not location.strip():
        return 5, "Location unclear - manual verification required"

    return 3, "Geographic eligibility requires verification"


# --------------------------------------------------
# 6. SALARY COMPATIBILITY
# --------------------------------------------------

def assess_salary_score(job):
    status = str(job.get("salary_status", "")).lower()

    if "within target" in status:
        return 5, "Advertised salary matches target"

    if not job.get("salary") or "not disclosed" in status:
        return 3, "Salary not disclosed - manual review needed"

    if "outside target" in status:
        return 2, "Advertised salary requires review"

    return 3, "Salary requires manual verification"


# --------------------------------------------------
# 7. MAIN JOB SCORING ENGINE
# --------------------------------------------------

def calculate_job_score(job):

    title = clean_text(job.get("title", ""))
    description = clean_text(job.get("description", ""))
    location = clean_text(job.get("location", ""))

    full_text = title + " " + description

    score = 0
    reasons = []

    # A. Job title relevance: maximum 35 points

    role_relevant, matched_groups = assess_role(title)

    if role_relevant:
        score += 35
        reasons.append(
            "Relevant career category: " + ", ".join(matched_groups)
        )

    # B. Core skills: maximum 30 points

    candidate_skills = CANDIDATE_PROFILE["core_skills"]

    matched_skills = find_matches(full_text, candidate_skills)

    skill_score = min(30, len(matched_skills) * 3)

    score += skill_score

    if matched_skills:
        reasons.append(
            "Matching skills: " + ", ".join(matched_skills[:10])
        )

    # C. Professional experience: maximum 20 points

    experience_skills = get_candidate_experience_skills()

    matched_experience = find_matches(full_text, experience_skills)

    experience_score = min(
        20,
        len(matched_experience) * 2
    )

    score += experience_score

    if matched_experience:
        reasons.append(
            "Relevant experience: "
            + ", ".join(matched_experience[:8])
        )

    # D. Location suitability: maximum 10 points

    location_score, eligibility_status = assess_location(
        location,
        description
    )

    score += location_score

    reasons.append(eligibility_status)

    # E. Salary suitability: maximum 5 points

    salary_score, salary_reason = assess_salary_score(job)

    score += salary_score
    reasons.append(salary_reason)

    # F. Prevent unrelated vacancies from ranking highly.

    if not role_relevant:
        score = min(score, 39)
        reasons.append(
            "Low title relevance - manual review required"
        )

    score = min(score, 100)

    # Match categories

    if score >= 80:
        category = "Excellent Match"

    elif score >= 65:
        category = "Strong Match"

    elif score >= 50:
        category = "Possible Match"

    elif score >= 40:
        category = "Review Manually"

    else:
        category = "Low Priority"

    return {
        "match_score": score,
        "match_category": category,
        "matching_reasons": reasons,
        "matched_skills": matched_skills,
        "matched_role_groups": matched_groups,
        "eligibility_status": eligibility_status,
        "salary_score": salary_score,
        "role_relevant": role_relevant,
    }


# --------------------------------------------------
# 8. RUN JOB MATCHER
# --------------------------------------------------

def run_matcher():

    print("\nREMOTE JOB HUNTER AI")
    print("====================")

    print("Candidate:", CANDIDATE_PROFILE["name"])
    print("Location:", CANDIDATE_PROFILE["job_preferences"]["location"])

    print("\nEvaluating vacancies against candidate profile...")

    jobs = collect_jobs()

    results = []

    for job in jobs:

        assessment = calculate_job_score(job)

        job.update(assessment)

        results.append(job)

    results.sort(
        key=lambda item: item["match_score"],
        reverse=True
    )

    print("\nVacancies evaluated:", len(results))

    print("\nTOP MATCHING VACANCIES")

    for job in results[:20]:

        print("\n-----------------------------")
        print("Position:", job.get("title"))
        print("Company:", job.get("company"))
        print("Match score:", job["match_score"], "/100")
        print("Category:", job["match_category"])
        print("Location:", job.get("location"))
        print("Eligibility:", job["eligibility_status"])
        print("Salary:", job.get("salary"))
        print("Reasons:", job["matching_reasons"])
        print("Application:", job.get("url"))

    return results


if __name__ == "__main__":
    run_matcher()
