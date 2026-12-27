
import os
import re
from ai.job_matcher import run_matcher


def clean_filename(text):
    """Create a safe filename from a job title or company name."""
    text = re.sub(r"[^a-zA-Z0-9_-]", "_", str(text))
    return text[:60].strip("_") or "job"


def generate_cover_letter(job):
    """Prepare a tailored cover letter draft."""

    title = job.get("title", "Remote Position")
    company = job.get("company", "the company")
    location = job.get("location", "Remote")
    skills = job.get("matched_skills", [])

    skill_text = ", ".join(skills[:5]) if skills else (
        "administration, executive support, and operations"
    )

    return f"""Dear Hiring Manager,

I am writing to express my interest in the {title} position
at {company}.

I bring professional experience in executive assistance,
administration, human resources, and operational support.
My background includes coordinating daily operations,
managing documentation, supporting management, and handling
professional communication.

My relevant strengths include {skill_text}. I am comfortable
working independently in remote environments and supporting
teams across different time zones.

I would welcome the opportunity to discuss how my experience
could contribute to your organisation.

Thank you for your time and consideration.

Kind regards,
[Your Name]
"""


def generate_recruiter_message(job):
    """Prepare a short LinkedIn or recruiter message."""

    title = job.get("title", "remote position")
    company = job.get("company", "your organisation")

    return f"""Hello,

I came across the {title} opportunity at {company} and would
like to express my interest.

I have experience in executive assistance, administration,
HR, and operations, and I am interested in contributing to
a remote team.

Would you be open to reviewing my profile for this opportunity?

Thank you for your time.

Best regards,
[Your Name]
"""


def generate_cv_suggestions(job):
    """Provide practical CV improvement suggestions."""

    return [
        "Highlight measurable achievements rather than listing duties alone.",
        "Emphasise executive assistance and administrative experience.",
        "Include examples of remote communication and coordination.",
        "Highlight relevant HR, recruitment, and onboarding experience.",
        "Use keywords from the employer's job description.",
        "Include relevant software, reporting, and project-management skills."
    ]


def prepare_application(job):
    """Create a complete application review document."""

    title = job.get("title", "Remote Position")
    company = job.get("company", "Company not specified")
    url = job.get("url", "No job link available")
    score = job.get("match_score", job.get("score", "Not available"))

    cover_letter = generate_cover_letter(job)
    recruiter_message = generate_recruiter_message(job)
    suggestions = generate_cv_suggestions(job)

    suggestions_text = "\n".join(
        f"- {suggestion}" for suggestion in suggestions
    )

    return f"""# JOB APPLICATION REVIEW

## Job Information

- Position: {title}
- Company: {company}
- Location: {job.get("location", "Not specified")}
- Salary: {job.get("salary", "Not disclosed")}
- Match Score: {score}
- Country Eligibility: {job.get("eligibility_status", "Needs verification")}
- Job URL: {url}
- Source: {job.get("source", "Not specified")}

## Draft Cover Letter

{cover_letter}

## Recruiter Message

{recruiter_message}

## CV Improvement Suggestions

{suggestions_text}

## Human Approval Checklist

- [ ] Verify that the job vacancy is still active.
- [ ] Confirm that applicants from Pakistan are eligible.
- [ ] Review the salary and employment conditions.
- [ ] Check the company and recruiter.
- [ ] Review and personalise the cover letter.
- [ ] Review the CV before sharing it.
- [ ] Approve the application manually.

IMPORTANT: This document is a draft only.
No application or message has been submitted.
"""


def main():
    print("Starting application preparation...")

    matched_jobs = run_matcher()

    if not matched_jobs:
        print("No matching jobs were found.")
        return

    os.makedirs("application_drafts", exist_ok=True)

    prepared_count = 0

    for job in matched_jobs:
        score = job.get("match_score", job.get("score", 0))

        if not isinstance(score, (int, float)) or score < 50:
            continue

        title = clean_filename(job.get("title", "job"))
        company = clean_filename(job.get("company", "company"))
        job_id = clean_filename(job.get("id", prepared_count + 1))

        filename = f"{company}_{title}_{job_id}.md"
        filepath = os.path.join("application_drafts", filename)

        draft = prepare_application(job)

        with open(filepath, "w", encoding="utf-8") as file:
            file.write(draft)

        prepared_count += 1
        print("Application draft created:", filepath)

    print("--------------------------------")
    print("Application preparation completed.")
    print("Total drafts created:", prepared_count)
    print("All drafts require your manual approval.")


if __name__ == "__main__":
    main()
