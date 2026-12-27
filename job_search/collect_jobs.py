
"""
Remote Job Hunter AI
Real job collection from Remotive's public API.
"""

import requests


REMOTIVE_API = "https://remotive.com/api/remote-jobs"


def collect_jobs():

    print("Connecting to Remotive...")

    try:
        response = requests.get(
            REMOTIVE_API,
            params={"limit": 100},
            timeout=30
        )

        response.raise_for_status()

        data = response.json()
        vacancies = data.get("jobs", [])

        jobs = []

        for vacancy in vacancies:

            job = {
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
            }

            jobs.append(job)

        print("Remotive connection successful.")
        print("Real vacancies retrieved:", len(jobs))

        return jobs

    except requests.RequestException as error:

        print("Unable to connect to Remotive.")
        print("Error:", error)

        return []


if __name__ == "__main__":

    vacancies = collect_jobs()

    for job in vacancies[:5]:

        print("\n-------------------------")
        print("Position:", job["title"])
        print("Company:", job["company"])
        print("Location:", job["location"])
        print("Salary:", job["salary"])
        print("Source:", job["source"])
        print("Original listing:", job["url"])
