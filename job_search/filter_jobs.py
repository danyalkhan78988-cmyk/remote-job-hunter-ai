
"""
Remote Job Hunter AI
Advanced worldwide job filtering engine.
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
    title = job.get("title", "").lower()

    return any(role in title for role in TARGET_ROLES)


def is_remote(job):
    # Remotive is specifically a remote-job platform.
    if job.get("source") == "Remotive":
        return True

    text = " ".join([
        job.get("title", ""),
        job.get("location", ""),
        job.get("description", ""),
    ]).lower()

    return any(word in text for word in REMOTE_KEYWORDS)


def assess_salary(job):
    """
    Estimate monthly USD salary when the currency
    and payment period are sufficiently clear.
    """

    salary = job.get("salary", "").strip().lower()

    if not salary:
        return "Not disclosed - manual review"

    # Do not convert salaries in other currencies.
    if any(symbol in salary for symbol in ["£", "€", "₹"]):
        return "Non-USD salary - manual review"

    if any(code in salary for code in ["eur", "gbp", "cad", "aud", "inr"]):
        return "Non-USD salary - manual review"

    if "usd" not in salary and "$" not in salary:
        return "Currency unclear - manual review"

    amounts = re.findall(r"\d[\d,]*(?:\.\d+)?", salary)

    if not amounts:
        return "Salary format unclear - manual review"

    values = [
        float(amount.replace(",", ""))
        for amount in amounts
    ]

    lowest = min(values)
    highest = max(values)

    if any(term in salary for term in ["hour", "hourly", "/hr"]):
        lowest = lowest * 40 * 52 / 12
        highest = highest * 40 * 52 / 12

    elif any(term in salary for term in ["year", "annual", "annually"]):
        lowest = lowest / 12
        highest = highest / 12

    elif any(term in salary for term in ["month", "monthly"]):
        pass

    else:
        return "Payment period unclear - manual review"

    if (
        lowest <= MAX_MONTHLY_SALARY
        and highest >= MIN_MONTHLY_SALARY
    ):
        return (
            f"Within target: estimated ${lowest:.0f}"
            f"-${highest:.0f}/month"
        )

    return (
        f"Outside target: estimated ${lowest:.0f}"
        f"-${highest:.0f}/month"
    )


def check_country_eligibility(job):
    location = job.get("location", "").strip().lower()

    if not location:
        return "Country eligibility not specified"

    worldwide_terms = [
        "worldwide",
        "anywhere",
        "global",
        "all countries",
    ]

    if any(term in location for term in worldwide_terms):
        return "Worldwide stated - verify employer requirements"

    if "pakistan" in location:
        return "Pakistan explicitly listed - verify requirements"

    return f"Location restriction or region: {location}"


def filter_jobs(jobs):

    selected_jobs = []

    for job in jobs:

        if not matches_role(job):
            continue

        if not is_remote(job):
            continue

        salary_status = assess_salary(job)

        # Keep unknown salaries for manual review.
        # Exclude only clearly out-of-range salaries.
        if salary_status.startswith("Outside target"):
            continue

        job["salary_status"] = salary_status

        job["eligibility_status"] = (
            check_country_eligibility(job)
        )

        selected_jobs.append(job)

    return selected_jobs


if __name__ == "__main__":

    all_jobs = collect_jobs()

    matching_jobs = filter_jobs(all_jobs)

    print("\nREMOTE JOB HUNTER AI")
    print("====================")

    print("Total vacancies collected:", len(all_jobs))
    print("Potentially suitable vacancies:", len(matching_jobs))

    for job in matching_jobs:

        print("\n----------------------------")
        print("Position:", job.get("title"))
        print("Company:", job.get("company"))
        print("Location:", job.get("location"))
        print("Salary:", job.get("salary"))
        print("Salary assessment:", job.get("salary_status"))
        print("Country eligibility:", job.get("eligibility_status"))
        print("Source:", job.get("source"))
        print("Apply:", job.get("url"))
