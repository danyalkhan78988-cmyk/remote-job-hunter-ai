
"""
Remote Job Hunter AI
Professional job matching engine.
"""

import re

from ai.profile import CANDIDATE_PROFILE
from job_search.collect_jobs import collect_jobs

def clean_text(text):
    """Normalize text for keyword matching."""

    text = re.sub(r"<[^>]+>", " ", str(text))
    text = re.sub(r"\s+", " ", text)

    return text.lower()

def calculate_job_score(job):

    title = clean_text(job.get("title", ""))
    description = clean_text(job.get("description", ""))
    location = clean_text(job.get("location", ""))

    full_text = title + " " + description

    score = 0
    reasons = []

    # 1. Relevant job title: 30 points

    target_roles = [
        role.lower()
        for role in CANDIDATE_PROFILE["target_roles"]
    ]

    role_match = any(
        role in title
        for role in target_roles
    )

    if role_match:
        score += 30
        reasons.append("Matches a preferred job title.")

    # 2. Skills compatibility: 25 points

    candidate_skills = CANDIDATE_PROFILE["core_skills"]

    matched_skills = [
        skill for skill in candidate_skills
        if clean_text(skill) in full_text
    ]

    skill_score = min(
        25,
        len(matched_skills) * 5
    )

    score += skill_score

    if matched_skills:
        reasons.append(
            "Matching skills: " + ", ".join(matched_skills)
        )

    # 3. Experience compatibility: 20 points

    experience_skills = []

    for experience in CANDIDATE_PROFILE["experience"]:
        experience_skills.extend(experience.get("skills", []))

    matched_experience = [
        skill for skill in experience_skills
        if clean_text(skill) in full_text
    ]

    experience_score = min(
        20,
        len(matched_experience) * 4
    )

    score += experience_score

    if matched_experience:
        reasons.append(
            "Relevant experience: "
            + ", ".join(matched_experience[:5])
        )

    # 4. Education compatibility: 10 points

    education = CANDIDATE_PROFILE["education"]

    education_score = 5

    if any(
        clean_text(degree) in full_text
        for degree in education
    ):
        education_score = 10
        reasons.append("Education matches the stated requirements.")

    score += education_score

    # 5. Remote and location suitability: 10 points

    worldwide_terms = [
        "worldwide",
        "anywhere",
        "global",
        "all countries",
    ]

    pakistan_terms = [
        "pakistan",
        "pakistani applicants",
    ]

    restricted_terms = [
        "us only",
        "usa only",
        "uk only",
        "canada only",
        "must be located in the united states",
    ]

    if any(term in location for term in restricted_terms):
        eligibility_score = 0

    elif any(
        term in location
        for term in worldwide_terms + pakistan_terms
    ):
        eligibility_score = 10

    elif not location:
        eligibility_score = 5

    else:
        eligibility_score = 3

    score += eligibility_score

    # 6. Salary compatibility: 5 points

    salary_status = job.get("salary_status", "")

    if salary_status.startswith("Within target"):
        score += 5
        reasons.append("Advertised salary matches the target.")

    elif "Not disclosed" in salary_status:
        score += 3
        reasons.append("Salary not disclosed; manual review needed.")

    else:
        score += 2

    # Final result

    score = min(score, 100)

    if score >= 85:
        category = "Excellent Match"

    elif score >= 70:
        category = "Strong Match"

    elif score >= 50:
        category = "Possible Match"

    else:
        category = "Low Priority"

    return {
        "match_score": score,
        "match_category": category,
        "matching_reasons": reasons,
        "matched_skills": matched_skills,
    }

def run_matcher():

    print("\nREMOTE JOB HUNTER AI")
    print("====================")
    print("Evaluating vacancies against candidate profile...")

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

    for job in results[:20]:

        print("\n-----------------------------")
        print("Position:", job.get("title"))
        print("Company:", job.get("company"))
        print("Match score:", job["match_score"], "/100")
        print("Category:", job["match_category"])
        print("Location:", job.get("location"))
        print("Salary:", job.get("salary"))
        print("Reasons:", job["matching_reasons"])
        print("Application:", job.get("url"))

    return results

if __name__ == "__main__":
    run_matcher()
