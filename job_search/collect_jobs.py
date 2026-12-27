
"""
Remote Job Hunter AI
Collects worldwide remote vacancies from Remotive and Jobicy.
"""

import requests

REMOTIVE_API = "https://remotive.com/api/remote-jobs"
JOBICY_API = "https://jobicy.com/api/jobs"
REQUEST_TIMEOUT = 30


def collect_remotive_jobs():
    """Collect remote vacancies from Remotive."""

    print("\nConnecting to Remotive...")
    jobs = []

    try:
        response = requests.get(
            REMOTIVE_API,
            params={"limit": 100},
            timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()

        data = response.json()

        for vacancy in data.get("jobs", []):
            jobs.append({
                "id": vacancy.get("id"),
                "title": vacancy.get("title", ""),
                "company": vacancy.get("company_name", ""),
                "location": vacancy.get("candidate_required_location", ""),
                "salary": vacancy.get("salary", ""),
                "description": vacancy.get("description", ""),
                "url": vacancy.get("url", ""),
                "source": "Remotive",
                "publication_date": vacancy.get("publication_date", ""),
                "job_type": vacancy.get("job_type", ""),
                "category": vacancy.get("category", "")
            })

        print("Remotive vacancies retrieved:", len(jobs))

    except (requests.RequestException, ValueError) as error:
        print("Remotive collection failed:", error)

    return jobs


def collect_jobicy_jobs():
    """Collect worldwide remote vacancies using cursor pagination."""

    print("\nConnecting to Jobicy...")
    jobs = []
    seen_ids = set()
    seen_cursors = set()
    cursor = None
    page_number = 0

    try:
        while True:
            params = {
                "count": 100,
                "order": "newest"
            }

            if cursor:
                params["cursor"] = cursor

            response = requests.get(
                JOBICY_API,
                params=params,
                headers={"Accept": "application/json"},
                timeout=REQUEST_TIMEOUT
            )
            response.raise_for_status()

            data = response.json()

            if data.get("success") is False:
                raise ValueError(data.get("error", "Jobicy API error"))

            page_jobs = data.get("jobs", [])
            page_number += 1

            for vacancy in page_jobs:
                job_id = vacancy.get("id")

                if job_id is None or job_id in seen_ids:
                    continue

                seen_ids.add(job_id)

                salary_min = vacancy.get("salaryMin")
                salary_max = vacancy.get("salaryMax")
                salary_currency = vacancy.get("salaryCurrency", "")
                salary_period = vacancy.get("salaryPeriod", "")

                salary = ""

                if salary_min is not None or salary_max is not None:
                    salary = (
                        f"{salary_min if salary_min is not None else 'Not specified'}"
                        f" - "
                        f"{salary_max if salary_max is not None else 'Not specified'}"
                        f" {salary_currency} / {salary_period}"
                    )

                category = vacancy.get("jobIndustry", [])

                if isinstance(category, list):
                    category = ", ".join(str(item) for item in category)

                description = (
                    (vacancy.get("jobExcerpt") or "")
                    + "\n"
                    + (vacancy.get("jobDescription") or "")
                )

                jobs.append({
                    "id": job_id,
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

            print(
                f"Jobicy page {page_number}: "
                f"{len(page_jobs)} vacancies"
            )

            next_cursor = data.get("nextCursor")

            if not next_cursor:
                break

            if next_cursor in seen_cursors:
                print("Repeated cursor detected. Stopping pagination.")
                break

            seen_cursors.add(next_cursor)
            cursor = next_cursor

        print("Total Jobicy vacancies retrieved:", len(jobs))

    except (requests.RequestException, ValueError) as error:
        print("Jobicy collection failed:", error)

    return jobs


def collect_jobs():
    """Collect and combine vacancies from all job sources."""

    print("\nStarting global remote job collection...")

    remotive_jobs = collect_remotive_jobs()
    jobicy_jobs = collect_jobicy_jobs()

    all_jobs = remotive_jobs + jobicy_jobs

    unique_jobs = {}

    for job in all_jobs:
        key = (job.get("source"), job.get("id"))

        if key not in unique_jobs:
            unique_jobs[key] = job

    jobs = list(unique_jobs.values())

    print("\nJob collection summary:")
    print("Remotive vacancies:", len(remotive_jobs))
    print("Jobicy vacancies:", len(jobicy_jobs))
    print("Total unique vacancies:", len(jobs))

    return jobs
