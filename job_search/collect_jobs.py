
"""
Remote Job Hunter AI
Collects remote vacancies from Remotive and Jobicy public APIs.
"""

import requests


REMOTIVE_API = "https://remotive.com/api/remote-jobs"
JOBICY_API = "https://jobicy.com/api/jobs"

REQUEST_TIMEOUT = 30

JOBICY_SEARCH_TERMS = (
    "executive assistant,administrative assistant,virtual assistant,"
    "hr assistant,hr coordinator,recruitment coordinator,"
    "data entry,operations assistant,office administrator"
)


def collect_remotive_jobs():
    """Collect remote vacancies from Remotive."""

    print("\nConnecting to Remotive...")

    try:
        response = requests.get(
            REMOTIVE_API,
            params={"limit": 100},
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()
        data = response.json()

        jobs = []

        for vacancy in data.get("jobs", []):

            jobs.append({
                "id": vacancy.get("id"),
                "title": vacancy.get("title", ""),
                "company": vacancy.get("company_name", ""),
                "location": vacancy.get(
                    "candidate_required_location", ""
                ),
                "salary": vacancy.get("salary", ""),
                "description": vacancy.get("description", ""),
                "url": vacancy.get("url", ""),
                "source": "Remotive",
                "publication_date": vacancy.get(
                    "publication_date", ""
                ),
                "job_type": vacancy.get("job_type", ""),
                "category": vacancy.get("category", "")
            })

        print("Remotive vacancies retrieved:", len(jobs))
        return jobs

    except (requests.RequestException, ValueError) as error:

        print("Remotive collection failed:", error)
        return []


def collect_jobicy_jobs():
    """Collect worldwide remote vacancies from Jobicy."""

    print("\nConnecting to Jobicy...")

    try:
        response = requests.get(
            JOBICY_API,
            params={
                "count": 100,
                "tag": JOBICY_SEARCH_TERMS,
                "order": "newest"
            },
            headers={"Accept": "application/json"},
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()
        data = response.json()

        jobs = []

        for vacancy in data.get("jobs", []):

            salary_min = vacancy.get("salaryMin")
            salary_max = vacancy.get("salaryMax")
            salary_currency = vacancy.get("salaryCurrency", "")
            salary_period = vacancy.get("salaryPeriod", "")

            salary = ""

            if salary_min is not None or salary_max is not None:
                salary = (
                    f"{salary_min or 'Not specified'} - "
                    f"{salary_max or 'Not specified'} "
                    f"{salary_currency} / {salary_period}"
                ).strip()

            category = vacancy.get("jobIndustry", [])

            if isinstance(category, list):
                category = ", ".join(str(item) for item in category)

            description = (
                vacancy.get("jobExcerpt", "")
                + "\n"
                + vacancy.get("jobDescription", "")
            )

            jobs.append({
                "id": vacancy.get("id"),
                "title": vacancy.get("jobTitle", ""),
                "company": vacancy.get("companyName", ""),
                "location": vacancy.get("jobGeo", ""),
                "salary": salary,
                "description": description,
                "url": vacancy.get("url", ""),
                "source": "Jobicy",
                "publication_date": vacancy.get("pubDate", ""),
                "job_type": vacancy.get("jobType", ""),
                "category": category
            })

        print("Jobicy vacancies retrieved:", len(jobs))
        return jobs

    except (requests.RequestException, ValueError) as error:

        print("Jobicy collection failed:", error)
        return []


def collect_jobs():
    """Collect and combine vacancies from all configured sources."""

    print("Starting worldwide remote job collection...")

    remotive_jobs = collect_remotive_jobs()
    jobicy_jobs = collect_jobicy_jobs()

    all_jobs = remotive_jobs + jobicy_jobs

    # Remove duplicate listings from the same source.
    unique_jobs = []
    seen = set()

    for job in all_jobs:

        job_key = (
            str(job.get("source", "")).lower(),
            str(job.get("id", ""))
        )

        if job_key in seen:
            continue

        seen.add(job_key)
        unique_jobs.append(job)

    print("\n--------------------------------")
    print("JOB COLLECTION SUMMARY")
    print("Remotive:", len(remotive_jobs))
    print("Jobicy:", len(jobicy_jobs))
    print("Total unique vacancies:", len(unique_jobs))
    print("--------------------------------")

    return unique_jobs


if __name__ == "__main__":

    vacancies = collect_jobs()

    for job in vacancies[:15]:

        print("\n-------------------------")
        print("Position:", job["title"])
        print("Company:", job["company"])
        print("Location:", job["location"])
        print("Salary:", job["salary"] or "Not disclosed")
        print("Source:", job["source"])
        print("Original listing:", job["url"])
