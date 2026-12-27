"""
Remote Job Hunter AI
Job filtering module.

Selects vacancies according to job title,
remote-work status, and monthly salary.
"""

import re
from collect_jobs import collect_jobs


# Our preferred job positions
TARGET_ROLES = [
    "executive assistant",
    "virtual assistant",
    "operations assistant",
    "administrative assistant",
]

# Monthly salary requirements in USD
MIN_MONTHLY_SALARY = 500
MAX_MONTHLY_SALARY = 1000


def matches_role(job):
    """Check whether the job matches our preferred positions."""

    title = job.get("title", "").lower()

    return any(role in title for role in TARGET_ROLES)


def is_remote(job):
    """Check whether the vacancy offers remote work."""

    location = job.get("location", "").lower()
    title = job.get("title", "").lower()

    remote_keywords = [
        "remote",
        "worldwide",
        "work from home",
        "anywhere",
    ]

    return any(
        word in location or word in title
        for word in remote_keywords
    )


def matches_salary(job):
    """Check whether the stated monthly salary overlaps our target."""

    salary = job.get("salary", "").lower()

    # For now, only evaluate salaries clearly stated as monthly.
    monthly_terms = ["month", "monthly", "per month"]

    if not any(term in salary for term in monthly_terms):
        return False

    amounts = re.findall(r"\d[\d,]*", salary)

    if not amounts:
        return False

    amounts = [int(amount.replace(",", "")) for amount in amounts]

    lowest_salary = min(amounts)
    highest_salary = max(amounts)

    return (
        lowest_salary <= MAX_MONTHLY_SALARY
        and highest_salary >= MIN_MONTHLY_SALARY
    )


def filter_jobs(jobs):
    """Return vacancies matching all our requirements."""

    selected_jobs = []

    for job in jobs:

        if (
            matches_role(job)
            and is_remote(job)
            and matches_salary(job)
        ):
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
        print("Application link:", job["url"])
      
