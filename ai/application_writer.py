
import os
import re
import html

from ai.job_matcher import run_matcher
from ai.profile import CANDIDATE_PROFILE


OUTPUT_DIR = "application_drafts"
MINIMUM_MATCH_SCORE = 50
MAX_EXPERIENCE_EXAMPLES = 3


def clean_filename(text):
    """Create a safe filename."""
    text = re.sub(r"[^a-zA-Z0-9_-]", "_", str(text))
    return text[:60].strip("_") or "job"


def get_candidate_name():
    return CANDIDATE_PROFILE.get("name", "Candidate")


def clean_text(value):
    """Convert text or HTML into readable plain text."""

    if value is None:
        return ""

    if isinstance(value, (list, tuple, set)):
        return " ".join(clean_text(item) for item in value)

    if isinstance(value, dict):
        return " ".join(clean_text(item) for item in value.values())

    text = str(value)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def get_job_description(job):
    """Read and clean the advertised job description."""

    return clean_text(
        job.get("description", "")
        or job.get("job_description", "")
        or job.get("jobDescription", "")
    )


def get_job_keywords(job):
    """Identify relevant terms from the vacancy."""

    description = get_job_description(job).lower()
    title = clean_text(job.get("title", "")).lower()

    skill_terms = [
        "administration",
        "administrative support",
        "executive assistance",
        "calendar management",
        "email management",
        "data entry",
        "data management",
        "record management",
        "records management",
        "documentation",
        "reporting",
        "microsoft excel",
        "google sheets",
        "human resources",
        "hr coordination",
        "recruitment",
        "onboarding",
        "employee records",
        "operations",
        "project coordination",
        "customer support",
        "communication",
        "research",
        "scheduling",
        "invoicing",
        "payroll",
        "database management",
        "confidential records",
        "stakeholder communication",
    ]

    found = []

    for term in skill_terms:
        if term in description or term in title:
            found.append(term)

    return found


def get_profile_skills():
    """Read the candidate's actual skills from the profile."""

    skills = CANDIDATE_PROFILE.get("core_skills", [])

    if isinstance(skills, dict):
        skills = list(skills.keys())

    if not isinstance(skills, list):
        skills = [skills]

    return [clean_text(skill) for skill in skills if clean_text(skill)]


def get_relevant_skills(job):
    """Select profile skills that are relevant to the vacancy."""

    profile_skills = get_profile_skills()
    description = get_job_description(job).lower()
    title = clean_text(job.get("title", "")).lower()

    matched_skills = job.get("matched_skills", [])

    if isinstance(matched_skills, str):
        matched_skills = [matched_skills]

    selected = []

    for skill in matched_skills:
        skill = clean_text(skill)

        if skill and skill not in selected:
            selected.append(skill)

    for skill in profile_skills:
        skill_lower = skill.lower()

        if (
            skill_lower in description
            or skill_lower in title
        ):
            if skill not in selected:
                selected.append(skill)

    return selected[:7]


def get_relevant_experience(job):
    """Select real employment entries relevant to the job."""

    experience = CANDIDATE_PROFILE.get("experience", [])

    if not isinstance(experience, list):
        return []

    description = get_job_description(job).lower()
    title = clean_text(job.get("title", "")).lower()
    job_text = title + " " + description

    results = []

    for entry in experience:
        if not isinstance(entry, dict):
            continue

        role = clean_text(
            entry.get("role")
            or entry.get("title")
            or entry.get("position")
            or entry.get("job_title")
        )

        company = clean_text(
            entry.get("company")
            or entry.get("employer")
            or entry.get("organisation")
        )

        skills = entry.get("skills", [])
        responsibilities = entry.get("responsibilities", [])

        evidence = " ".join([
            role,
            company,
            clean_text(skills),
            clean_text(responsibilities),
            clean_text(entry.get("description", "")),
        ])

        evidence_lower = evidence.lower()

        words = [
            "administration",
            "executive",
            "assistant",
            "human resources",
            "hr",
            "recruitment",
            "onboarding",
            "operations",
            "data entry",
            "records",
            "finance",
            "coordination",
            "remote",
            "management",
        ]

        score = 0

        for word in words:
            if word in job_text and word in evidence_lower:
                score += 1

        if role:
            results.append({
                "role": role,
                "company": company,
                "score": score,
            })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:MAX_EXPERIENCE_EXAMPLES]


def get_experience_text(job):
    """Format relevant employment history without inventing details."""

    entries = get_relevant_experience(job)

    if not entries:
        return (
            "My professional background includes administration, "
            "executive support, HR coordination and operations."
        )

    lines = []

    for entry in entries:
        line = entry["role"]

        if entry["company"]:
            line += " at " + entry["company"]

        lines.append(line)

    return "; ".join(lines)


def generate_cover_letter(job):
    """Generate a job-description-aware cover letter."""

    name = get_candidate_name()
    title = clean_text(job.get("title", "Remote Position"))
    company = clean_text(
        job.get("company", "your organisation")
    )

    skills = get_relevant_skills(job)
    experience = get_experience_text(job)
    keywords = get_job_keywords(job)

    if skills:
        skill_text = ", ".join(skills[:5])
    else:
        skill_text = (
            "administrative support, executive assistance, "
            "HR coordination and operational support"
        )

    if keywords:
        requirement_text = ", ".join(keywords[:4])
        requirement_paragraph = (
            "The advertised role highlights areas such as "
            + requirement_text
            + ". These responsibilities align with my "
            "professional background and relevant skills."
        )
    else:
        requirement_paragraph = (
            "I am interested in contributing my administrative, "
            "coordination and organisational experience to your team."
        )

    return f"""Dear Hiring Manager,

I am writing to apply for the {title} position at {company}.

I bring over 10 years of combined professional experience
in administration, executive assistance, human resources,
recruitment coordination and operational support.

My relevant professional experience includes:
{experience}.

Throughout my career, I have supported management,
coordinated administrative activities, maintained professional
records, assisted with recruitment and onboarding, prepared
reports and handled professional correspondence.

My relevant skills for this opportunity include {skill_text}.

{requirement_paragraph}

I am comfortable working independently, managing competing
priorities and communicating with colleagues and stakeholders
in professional remote working environments.

I would welcome the opportunity to discuss how my experience
and skills could contribute to {company}.

Thank you for your time and consideration.

Kind regards,
{name}
"""


def generate_recruiter_message(job):
    """Generate a personalised recruiter message."""

    name = get_candidate_name()
    title = clean_text(job.get("title", "remote position"))
    company = clean_text(
        job.get("company", "your organisation")
    )

    skills = get_relevant_skills(job)

    if skills:
        skill_text = ", ".join(skills[:3])
    else:
        skill_text = (
            "administration, executive support and operations"
        )

    return f"""Hello,

I am interested in the {title} opportunity at {company}.

I have over 10 years of combined experience in administration,
executive assistance, HR coordination and operations.

My relevant skills include {skill_text}.

I would appreciate the opportunity to have my profile
considered for this position.

Thank you for your time.

Best regards,
{name}
"""


def generate_cv_suggestions(job):
    """Generate vacancy-specific CV recommendations."""

    suggestions = []

    keywords = get_job_keywords(job)

    if keywords:
        suggestions.append(
            "Prioritise these relevant vacancy keywords where "
            "supported by your actual experience: "
            + ", ".join(keywords[:7]) + "."
        )

    suggestions.extend([
        "Place the most relevant professional experience near the top of your CV.",
        "Use specific examples of responsibilities that match this vacancy.",
        "Include measurable achievements only when they can be verified.",
        "Highlight remote communication and independent working experience where applicable.",
        "Keep employment dates, qualifications and job titles consistent with your original CV.",
    ])

    return suggestions


def get_salary_review(job):
    """Preserve advertised salary and flag missing payment details."""

    salary = clean_text(job.get("salary", ""))

    if not salary:
        return "Not disclosed - confirm directly with employer."

    period_pattern = (
        r"\b(hour|hourly|week|weekly|month|monthly|"
        r"year|yearly|annual|annually)\b"
    )

    if not re.search(period_pattern, salary, re.IGNORECASE):
        return (
            salary
            + " (Payment period not confirmed; verify with employer.)"
        )

    return salary


def prepare_application(job):
    """Create a complete personalised application review."""

    title = clean_text(job.get("title", "Remote Position"))
    company = clean_text(
        job.get("company", "Company not specified")
    )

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
- Location: {clean_text(job.get("location", "Not specified"))}
- Salary: {get_salary_review(job)}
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
- [ ] Verify salary, currency and payment frequency.
- [ ] Check the employer and recruiter.
- [ ] Review the job description and requirements.
- [ ] Review and personalise the cover letter.
- [ ] Verify every CV statement before sharing it.
- [ ] Approve the application manually.

IMPORTANT:

This document is an application draft only.
No application, email or recruiter message has been submitted.
Your approval is required before any application is sent.
"""


def create_output_folder():
    """Create the output folder and its information file."""

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    readme_path = os.path.join(OUTPUT_DIR, "README.md")

    with open(readme_path, "w", encoding="utf-8") as file:
        file.write(
            "# Remote Job Hunter AI - Application Drafts\n\n"
            "Personalised application preparation documents.\n\n"
            "All applications require manual review and approval.\n"
            "No applications are automatically submitted.\n"
        )


def main():
    print("Starting application preparation...")

    create_output_folder()

    matched_jobs = run_matcher()

    if not matched_jobs:
        print("No matching jobs were found.")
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
    print("All drafts require manual approval.")


if __name__ == "__main__":
    main()
