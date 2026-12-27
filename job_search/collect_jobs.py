"""
Remote Job Hunter AI
First job collection module.
"""

def collect_jobs():
    """
    Collect job vacancies from approved job sources.
    This is the initial test version.
    """

    jobs = [
        {
            "title": "Remote Executive Assistant",
            "company": "Example Company",
            "location": "Remote",
            "salary": "$700/month",
            "source": "Demo Data",
            "url": "https://example.com"
        },
        {
            "title": "Virtual Assistant",
            "company": "Example Organization",
            "location": "Worldwide Remote",
            "salary": "$800/month",
            "source": "Demo Data",
            "url": "https://example.com"
        }
    ]

    return jobs


if __name__ == "__main__":
    vacancies = collect_jobs()

    for job in vacancies:
        print("----------------------------")
        print("Job Title:", job["title"])
        print("Company:", job["company"])
        print("Location:", job["location"])
        print("Salary:", job["salary"])
        print("Source:", job["source"])
        print("Apply:", job["url"])
