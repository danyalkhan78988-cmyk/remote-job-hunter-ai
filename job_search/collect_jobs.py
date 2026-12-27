
def collect_jobicy_jobs():
    """Collect worldwide remote vacancies using pagination."""

    print("\nConnecting to Jobicy...")

    jobs = []
    seen_ids = set()
    cursor = None
    page_number = 0

    try:
        while True:

            params = {
                "count": 100,
                "tag": JOBICY_SEARCH_TERMS,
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

            page_jobs = data.get("jobs", [])
            page_number += 1

            for vacancy in page_jobs:

                job_id = vacancy.get("id")

                if job_id in seen_ids:
                    continue

                seen_ids.add(job_id)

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
                    category = ", ".join(
                        str(item) for item in category
                    )

                description = (
                    vacancy.get("jobExcerpt", "")
                    + "\n"
                    + vacancy.get("jobDescription", "")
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

            cursor = data.get("nextCursor")

            if not cursor:
                break

        print("Total Jobicy vacancies retrieved:", len(jobs))

        return jobs

    except (requests.RequestException, ValueError) as error:

        print("Jobicy collection failed:", error)
        return jobs
