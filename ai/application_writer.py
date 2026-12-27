
import os
import re

from ai.job_matcher import run_matcher
from ai.profile import CANDIDATE_PROFILE


OUTPUT_DIR = "application_drafts"
MINIMUM_MATCH_SCORE = 50


def clean_filename(text):
    """Create a safe filename."""
    text = re.sub(r"[^a-zA-Z0-9_-]", "_", str(text))
    return text[:60].strip("_") or "job"


def get_candidate_name():
    return CANDIDATE_PROFILE.get("name", "Candidate")


def generate_cover_letter(job):
    """Prepare a tailored cover letter draft."""

    name = get_candidate_name()
    title = job.get("title", "Remote Position")
    company = job.get("company", "the company")
    skills = job.get("matched_skills", [])

    skill_text = ", ".join(skills[:5]) if skills else (
        "administration, executive support, HR, and operations"
    )

    return f"""Dear Hiring Manager,

I am writing to express my interest in the {title} position
at {company}.

I bring over 10 years of combined experience in administrative
management, executive assistance, human resources, recruitment,
and operational support.

Throughout my professional experience, I have supported senior
management, coordinated office operations, maintained confidential
records, assisted with recruitment and onboarding, prepared
reports, and managed professional correspondence.

My relevant strengths include {skill_text}.

I am comfortable working independently, communicating with
international teams, and managing responsibilities in remote
working environments.

I would welcome the opportunity to discuss how my experience
could contribute to your organisation.

Thank you for your time and consideration.

Kind regards,
{name}
"""


def generate_recruiter_message(job):
    """Prepare a recruiter outreach message."""

    name = get_candidate_name()
    title = job.get("title", "remote position")
    company = job.get("company", "your organisation")

    return f"""Hello,

I came across the {title} opportunity at {company} and would
like to express my interest.

I have over 10 years of combined experience in executive
assistance, administration, HR coordination, and operations.

I would appreciate the opportunity to have my profile
considered for this position.

Thank you for your time.

Best regards,
{name}
"""


def generate_cv_suggestions(job):
    """Provide practical CV improvement suggestions."""

    return [
        "Highlight measurable achievements wherever possible.",
        "Emphasise experience relevant to the advertised position.",
        "Include examples of remote communication and coordination.",
        "Highlight relevant recruitment, onboarding, and HR experience.",
        "Use relevant keywords from the employer's job description.",
        "Showcase Excel, Google Sheets, reporting, and administration skills."
    ]


def prepare_application(job):
    """Create a complete application review document."""

    title = job.get("title", "Remote Position")
    company = job.get("company", "Company not specified")
    url = job.get("url", "No job link available")
    score = job.get("match_score", job.get("score", 0))

    cover_letter = generate_cover_letter(job)
    recruiter_message = generate_recruiter_message(job)
    suggestions = generate_cv_suggestions(job)

    suggestions_text = "\n".join(
        f"- {suggestion}" for suggestion in suggestions
    )

    return f"""# JOB APPLICATION REVIEW

## Candidate Information

- Candidate: {get_candidate_name()}

## Job Information

- Position: {title}
- Company: {company}
- Location: {job.get("location", "Not specified")}
- Salary: {job.get("salary", "Not disclosed")}
- Match Score: {score}/100
- Country Eligibility: {job.get("eligibility_status", "Needs manual verification")}
- Job URL: {url}
- Source: {job.get("source", "Not specified")}

## Draft Cover Letter

{cover_letter}

## Recruiter Message

{recruiter_message}

## CV Improvement Suggestions

{suggestions_text}

## Human Approval Checklist

- [ ] Verify that the vacancy is still active.
- [ ] Confirm that applicants from Pakistan are eligible.
- [ ] Verify the salary and payment arrangements.
- [ ] Check the employer and recruiter.
- [ ] Review and personalise the cover letter.
- [ ] Review the CV before sharing it.
- [ ] Approve the application manually.

IMPORTANT:
This document is a draft only.
No application, email, or recruiter message has been submitted.
Your approval is required before any application is sent.
"""


def create_output_folder():
    """Ensure the output folder and its summary file exist."""

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    readme_path = os.path.join(OUTPUT_DIR, "README.md")

    with open(readme_path, "w", encoding="utf-8") as file:
        file.write(
            "# Remote Job Hunter AI - Application Drafts\n\n"
            "This folder contains application preparation documents.\n\n"
            "All applications require manual review and approval.\n"
            "The system does not automatically submit applications.\n"
        )


def main():
    print("Starting application preparation...")

    create_output_folder()

    matched_jobs = run_matcher()

    if not matched_jobs:
        print("No matching jobs were found.")
        print("Output folder has been created.")
        return

    prepared_count = 0

    for job in matched_jobs:

        score = job.get("match_score", job.get("score", 0))

        try:
            score = float(score)
        except (TypeError, ValueError):
            continue

        if score < MINIMUM_MATCH_SCORE:
            continue

        if job.get("role_relevant") is False:
            continue

        title = clean_filename(job.get("title", "job"))
        company = clean_filename(job.get("company", "company"))
        job_id = clean_filename(
            job.get("id", prepared_count + 1)
        )

        filename = f"{company}_{title}_{job_id}.md"
        filepath = os.path.join(OUTPUT_DIR, filename)

        draft = prepare_application(job)

        with open(filepath, "w", encoding="utf-8") as file:
            file.write(draft)

        prepared_count += 1

        print("Application draft created:", filepath)

    print("--------------------------------")
    print("Application preparation completed.")
    print("Jobs evaluated:", len(matched_jobs))
    print("Total drafts created:", prepared_count)
    print("All drafts require your manual approval.")


if __name__ == "__main__":
    main()
