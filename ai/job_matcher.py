
"""
Remote Job Hunter AI
Integrated job filtering and AI candidate-matching engine.
"""

import re

from ai.profile import CANDIDATE_PROFILE
from job_search.collect_jobs import collect_jobs
from job_search.filter_jobs import filter_jobs


# --------------------------------------------------
# 1. TEXT NORMALIZATION
# --------------------------------------------------

def clean_text(text):
    """Remove HTML and normalize text for matching."""

    if text is None:
        return ""

    text = re.sub(r"<[^>]+>", " ", str(text))
    text = re.sub(r"&nbsp;|&#39;|&amp;", " ", text, flags=re.I)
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
        "office manager",
        "virtual assistant",
        "personal assistant",
        "remote office assistant",
        "administrative coordinator",
        "admin assistant",
        "admin officer",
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
        "records management",
        "document controller",
    ],

    "operations": [
        "operations assistant",
        "operations coordinator",
        "operations administrator",
        "operations officer",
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
    """Find unique candidate skills mentioned in job text."""

    matches = []

    for keyword in keywords:
        normalized = clean_text(keyword)

        if normalized and normalized in text:
            matches.append(keyword)

    return list(dict.fromkeys(matches))


def get_candidate_experience_skills():
    skills = []

    for experience in CANDIDATE_PROFILE.get("experience", []):
        skills.extend(experience.get("skills", []))

    return list(dict.fromkeys(skills))


# --------------------------------------------------
# 4. JOB TITLE RELEVANCE
# --------------------------------------------------

def assess_role(title, filtered_groups=None):
    """Identify vacancies relevant to candidate career paths."""

    title = clean_text(title)
    matched_groups = []

    for group, titles in ROLE_GROUPS.items():
        if any(clean_text(role) in title for role in titles):
            matched_groups.append(group)

    # Preserve relevant groups identified by the filtering engine.
    for group in filtered_groups or []:
        if group not in matched_groups:
            matched_groups.append(group)

    if matched_groups:
        return True, matched_groups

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
# 5. LOCATION ELIGIBILITY SCORING
# --------------------------------------------------

def assess_location_score(job):
    """Use the filtering engine's eligibility assessment."""

    status = clean_text(job.get("eligibility_status", ""))

    if "worldwide stated" in status or "pakistan explicitly listed" in status:
        return 10, status

    if "pakistan explicitly excluded" in status:
        return 0, status

    if "country eligibility not specified" in status:
        return 5, status

    if "unclear" in status or "requires verification" in status:
        return 3, status

    return 5, status or "Country eligibility requires manual verification"


# --------------------------------------------------
# 6. SALARY COMPATIBILITY
# --------------------------------------------------

def assess_salary_score(job):
    """Reward suitable salaries without excluding higher-paying jobs."""

    status = clean_text(job.get("salary_status", ""))

    if "within monthly target" in status:
        return 5, "Advertised salary matches monthly target"

    if "above monthly target" in status:
        return 5, "Advertised salary exceeds target - attractive opportunity"

    if "overlaps monthly target" in status:
        return 4, "Salary range overlaps monthly target"

    if "below monthly target" in status:
        return 2, "Salary appears below target - review opportunity"

    if not job.get("salary"):
        return 3, "Salary not disclosed - manual review needed"

    return 3, "Salary requires manual verification"


# --------------------------------------------------
# 7. MAIN JOB SCORING ENGINE
# --------------------------------------------------

def calculate_job_score(job):

    title = clean_text(job.get("title", ""))
    description = clean_text(job.get("description", ""))

    full_text = title + " " + description

    score = 0
    reasons = []

    # A. Job title relevance: maximum 35 points

    role_relevant, matched_groups = assess_role(
        title,
        job.get("role_groups", [])
    )

    if role_relevant:
        score += 35
        reasons.append(
            "Relevant career category: " + ", ".join(matched_groups)
        )

    # B. Core skills: maximum 30 points

    candidate_skills = CANDIDATE_PROFILE.get("core_skills", [])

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

    experience_score = min(20, len(matched_experience) * 2)

    score += experience_score

    if matched_experience:
        reasons.append(
            "Relevant experience: "
            + ", ".join(matched_experience[:8])
        )

    # D. Location suitability: maximum 10 points

    location_score, eligibility_status = assess_location_score(job)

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
        "matched_experience_skills": matched_experience,
        "matched_role_groups": matched_groups,
        "eligibility_status": eligibility_status,
        "salary_score": salary_score,
        "role_relevant": role_relevant,
    }


# --------------------------------------------------
# 8. INTEGRATED JOB MATCHER
# --------------------------------------------------

def run_matcher():

    print("\nREMOTE JOB HUNTER AI")
    print("====================")

    print("Candidate:", CANDIDATE_PROFILE.get("name", "Candidate"))

    preferences = CANDIDATE_PROFILE.get("job_preferences", {})

    print(
        "Candidate location:",
        preferences.get("candidate_base_country", "Pakistan")
    )

    print("\nCollecting vacancies...")

    all_jobs = collect_jobs()

    print("\nApplying advanced worldwide job filters...")

    jobs = filter_jobs(all_jobs)

    print("Vacancies collected:", len(all_jobs))
    print("Relevant remote vacancies:", len(jobs))

    results = []

    print("\nEvaluating candidate-job compatibility...")

    for job in jobs:

        assessment = calculate_job_score(job)

        job.update(assessment)

        results.append(job)

    # Rank by candidate match, then listing quality.
    results.sort(
        key=lambda item: (
            item.get("match_score", 0),
            item.get("quality_score", 0),
        ),
        reverse=True,
    )

    excellent = sum(
        1 for job in results
        if job["match_category"] == "Excellent Match"
    )

    strong = sum(
        1 for job in results
        if job["match_category"] == "Strong Match"
    )

    print("\nMATCHING SUMMARY")
    print("----------------")
    print("Vacancies evaluated:", len(results))
    print("Excellent matches:", excellent)
    print("Strong matches:", strong)

    print("\nTOP MATCHING VACANCIES")

    for job in results[:20]:

        print("\n--------------------------------")
        print("Position:", job.get("title"))
        print("Company:", job.get("company"))
        print("Match score:", job["match_score"], "/100")
        print("Category:", job["match_category"])
        print("Location:", job.get("location"))
        print("Work arrangement:", job.get("work_arrangement"))
        print("Eligibility:", job.get("eligibility_status"))
        print("Salary:", job.get("salary"))
        print("Salary assessment:", job.get("salary_status"))
        print("Quality score:", job.get("quality_score"))
        print("Freshness:", job.get("freshness_status"))
        print("Reasons:", job["matching_reasons"])
        print("Application:", job.get("url"))

    return results


if __name__ == "__main__":
    run_matcher()
