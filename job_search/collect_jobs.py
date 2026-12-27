def collect_jobs():
    """Collect and combine vacancies from all job sources."""

    print("\nStarting global remote job collection...")

    remotive_jobs = collect_remotive_jobs()
    jobicy_jobs = collect_jobicy_jobs()

    all_jobs = remotive_jobs + jobicy_jobs

    unique_jobs = {}

    for job in all_jobs:
        job_id = job.get("id")
        source = job.get("source", "")

        key = (source, job_id)

        if key not in unique_jobs:
            unique_jobs[key] = job

    jobs = list(unique_jobs.values())

    print("\nJob collection summary:")
    print("Remotive vacancies:", len(remotive_jobs))
    print("Jobicy vacancies:", len(jobicy_jobs))
    print("Total unique vacancies:", len(jobs))

    return jobs
