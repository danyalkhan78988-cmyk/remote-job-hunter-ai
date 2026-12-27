
"""
Remote Job Hunter AI
Worldwide job filtering engine.
"""

import re

from collect_jobs import collect_jobs
from config import (
    TARGET_ROLES,
    MIN_MONTHLY_SALARY,
    MAX_MONTHLY_SALARY,
    REMOTE_KEYWORDS,
)


def matches_role(job):
    """Check whether the vacancy matches our target positions."""

    title = job.get("title", "").lower()

    return any(role in title for role in TARGET_ROLES)


def is_remote(job):
    """Check whether the vacancy is remote."""

    text = " ".join([
        job.get("title", ""),
        job.get("location", ""),
        job.get("description", ""),
    ]).lower()

    return any(keyword in text for keyword in REMOTE_KEYWORDS)


def matches_salary(job):
    """Check whether the stated monthly USD salary matches our target."""

    salary = job.get("salary", "").lower()

    if not any(term in salary for term in ["month", "monthly"]):
        return False

    amounts = re.findall(r"\d[\d,]*", salary)

    if not amounts:
        return False

    amounts = [
        int(amount.replace(",", ""))
        for amount in amounts
    ]

    lowest = min(amounts)
    highest = max(amounts)

    return (
        lowest <= MAX_MONTHLY_SALARY
        and highest >= MIN_MONTHLY_SALARY
    )


def check_country_eligibility(job):
    """Flag whether worldwide eligibility is confirmed or needs checking."""

    text = " ".join([
        job.get("location", ""),
        job.get("country", ""),
        job.get("eligibility", ""),
        job.get("description", ""),
    ]).lower()

    worldwide_terms = [
        "worldwide",
        "work from anywhere",
        "anywhere in the world",
        "global remote",
        "open to all countries",
    ]

    pakistan_terms = [
        "pakistan",
        "pakistani applicants",
    ]

    if any(term in text for term in worldwide_terms + pakistan_terms):
        return "Potentially eligible - verify employer requirements"

    return "Country eligibility needs verification"


def filter_jobs(jobs):
    """Select vacancies matching the configured requirements."""

    selected_jobs = []

    for job in jobs:

        if (
            matches_role(job)
            and is_remote(job)
            and matches_salary(job)
        ):

            job["eligibility_status"] = check_country_eligibility(job)

            selected_jobs.append(job)

    return selected_jobs


if __name__ == "__main__":

    all_jobs = collect_jobs()
    matching_jobs = filter_jobs(all_jobs)

    print("\nREMOTE JOB HUNTER AI")
    print("====================")

    print("Total jobs collected:", len(all_jobs))
    print("Matching jobs found:", len(matching_jobs))

    for job in matching_jobs:

        print("\n----------------------------")
        print("Position:", job["title"])
        print("Company:", job["company"])
        print("Location:", job["location"])
        print("Salary:", job["salary"])
        print("Eligibility:", job["eligibility_status"])
        print("Application link:", job["url"])
