
"""
Remote Job Hunter AI
Advanced worldwide remote-job filtering and quality assessment engine.

This module:
- Identifies relevant professional roles.
- Excludes hybrid and on-site vacancies.
- Assesses salary without making unsafe currency assumptions.
- Checks geographical eligibility.
- Flags suspicious and incomplete listings.
- Evaluates job freshness and listing quality.
- Preserves potentially useful opportunities for manual review.
"""

import re
from datetime import datetime, timezone
from copy import deepcopy

try:
    from .collect_jobs import collect_jobs
    from .config import (
        TARGET_ROLES,
        MIN_MONTHLY_SALARY,
        MAX_MONTHLY_SALARY,
        REMOTE_KEYWORDS,
    )
except ImportError:
    from collect_jobs import collect_jobs
    from config import (
        TARGET_ROLES,
        MIN_MONTHLY_SALARY,
        MAX_MONTHLY_SALARY,
        REMOTE_KEYWORDS,
    )


# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------

ROLE_GROUPS = {
    "executive_administration": [
        "executive assistant",
        "senior executive assistant",
        "executive secretary",
        "administrative assistant",
        "senior administrative assistant",
        "administrative officer",
        "office administrator",
        "office assistant",
        "office coordinator",
        "office manager",
        "virtual assistant",
        "personal assistant",
        "remote assistant",
        "administrative coordinator",
        "admin assistant",
        "admin officer",
        "admin coordinator",
    ],

    "human_resources": [
        "hr assistant",
        "hr coordinator",
        "hr administrator",
        "hr officer",
        "hr operations",
        "human resources assistant",
        "human resources coordinator",
        "human resources administrator",
        "people operations",
        "people coordinator",
        "personnel assistant",
        "employee records",
    ],

    "recruitment": [
        "recruitment coordinator",
        "recruitment assistant",
        "recruiter",
        "talent acquisition",
        "recruiting coordinator",
        "recruiting assistant",
        "onboarding specialist",
        "onboarding coordinator",
        "candidate coordinator",
    ],

    "data_entry": [
        "data entry specialist",
        "data entry operator",
        "data entry clerk",
        "data entry assistant",
        "data management assistant",
        "data administrator",
        "records administrator",
        "records assistant",
        "records management",
        "document controller",
        "document management",
    ],

    "operations": [
        "operations assistant",
        "operations coordinator",
        "operations administrator",
        "operations officer",
        "business support assistant",
        "business support coordinator",
        "project administrative assistant",
        "project assistant",
        "project coordinator",
        "project administrator",
        "administrative operations",
        "business operations",
    ],
}


HYBRID_TERMS = [
    "hybrid position",
    "hybrid role",
    "hybrid work",
    "hybrid working",
    "partially remote",
    "partly remote",
    "remote and office",
    "office and remote",
    "days in office",
    "office attendance required",
    "onsite attendance required",
    "on-site attendance required",
]

ONSITE_TERMS = [
    "on-site only",
    "onsite only",
    "office-based only",
    "must work from office",
    "must be office based",
    "fully office based",
    "in-person only",
    "no remote work",
    "not a remote position",
]

WORLDWIDE_TERMS = [
    "worldwide",
    "work from anywhere",
    "anywhere in the world",
    "globally",
    "global remote",
    "all countries",
    "international applicants",
]

RESTRICTION_TERMS = [
    "must be based in",
    "must reside in",
    "only applicants from",
    "candidates must be located in",
    "residents of",
    "eligible to work in",
    "work authorization required",
    "right to work in",
    "country restriction",
]

SUSPICIOUS_TERMS = [
    "pay to apply",
    "application fee",
    "registration fee",
    "pay for training",
    "purchase equipment from us",
    "guaranteed income",
    "no experience required earn",
    "send your password",
    "bank password",
    "crypto deposit",
]

KNOWN_REMOTE_SOURCES = [
    "remotive",
    "jobicy",
]


# ---------------------------------------------------------
# TEXT UTILITIES
# ---------------------------------------------------------

def clean_text(value):
    """Convert values into normalised searchable text."""

    if value is None:
        return ""

    if isinstance(value, (list, tuple, set)):
        return " ".join(clean_text(item) for item in value)

    if isinstance(value, dict):
        return " ".join(clean_text(item) for item in value.values())

    text = str(value)

    text = re.sub(r"<[^>]*>", " ", text)
    text = re.sub(r"&nbsp;", " ", text, flags=re.I)
    text = re.sub(r"&amp;", "&", text, flags=re.I)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def get_job_text(job):
    """Combine vacancy fields for analysis."""

    return " ".join([
        clean_text(job.get("title", "")),
        clean_text(job.get("location", "")),
        clean_text(job.get("description", "")),
        clean_text(job.get("category", "")),
    ]).lower()


# ---------------------------------------------------------
# ROLE CLASSIFICATION
# ---------------------------------------------------------

def matches_role(job):
    """Identify jobs relevant to the candidate's target roles."""

    title = clean_text(job.get("title", "")).lower()

    if not title:
        return False

    for role in TARGET_ROLES:
        if clean_text(role).lower() in title:
            return True

    for group_roles in ROLE_GROUPS.values():
        for role in group_roles:
            if role in title:
                return True

    return False


def get_role_groups(job):
    """Return matching professional role categories."""

    title = clean_text(job.get("title", "")).lower()
    matched_groups = []

    for group, roles in ROLE_GROUPS.items():
        if any(role in title for role in roles):
            matched_groups.append(group)

    return matched_groups


# ---------------------------------------------------------
# REMOTE WORK CLASSIFICATION
# ---------------------------------------------------------

def is_remote(job):
    """
    Accept remote vacancies.
    Explicit hybrid and on-site arrangements are rejected.
    """

    text = get_job_text(job)

    if any(term in text for term in HYBRID_TERMS):
        return False

    if any(term in text for term in ONSITE_TERMS):
        return False

    source = clean_text(job.get("source", "")).lower()

    # Both supported sources specialise in remote vacancies.
    if any(name in source for name in KNOWN_REMOTE_SOURCES):
        return True

    if any(keyword in text for keyword in REMOTE_KEYWORDS):
        return True

    if re.search(r"\bremote\b", text):
        return True

    return False


def classify_work_arrangement(job):
    """Explain the detected working arrangement."""

    text = get_job_text(job)

    if any(term in text for term in HYBRID_TERMS):
        return "Hybrid - excluded"

    if any(term in text for term in ONSITE_TERMS):
        return "On-site - excluded"

    if is_remote(job):
        return "Remote - accepted for further review"

    return "Remote status unclear - excluded"


# ---------------------------------------------------------
# SALARY ASSESSMENT
# ---------------------------------------------------------

def parse_salary_amounts(salary):
    """
    Parse salary amounts including:
    $35.3k - $52k
    USD 35,300 - 52,000
    $500 per month
    """

    salary = clean_text(salary).lower()

    matches = re.findall(
        r"(?<![a-z])(\d+(?:,\d{3})*(?:\.\d+)?)\s*(k)?",
        salary
    )

    amounts = []

    for number, thousands in matches:
        value = float(number.replace(",", ""))

        if thousands:
            value *= 1000

        if value > 0:
            amounts.append(value)

    return amounts


def detect_currency(salary):
    """Detect currency without assuming an ambiguous symbol."""

    salary = clean_text(salary).lower()

    if "usd" in salary or "$" in salary:
        return "USD"

    if "gbp" in salary or "£" in salary:
        return "GBP"

    if "eur" in salary or "€" in salary:
        return "EUR"

    if "cad" in salary:
        return "CAD"

    if "aud" in salary:
        return "AUD"

    if "inr" in salary or "₹" in salary:
        return "INR"

    if "pkr" in salary or "₨" in salary:
        return "PKR"

    return "Unknown"


def detect_salary_period(salary):
    """Identify advertised salary payment frequency."""

    salary = clean_text(salary).lower()

    if re.search(r"\b(hour|hourly|per hour|/hr)\b", salary):
        return "hourly"

    if re.search(r"\b(week|weekly|per week)\b", salary):
        return "weekly"

    if re.search(r"\b(month|monthly|per month)\b", salary):
        return "monthly"

    if re.search(r"\b(year|yearly|annual|annually|per year)\b", salary):
        return "annual"

    return "unknown"


def assess_salary(job):
    """
    Assess salary against the USD monthly target.

    Unclear salary information is never treated as confirmed.
    """

    salary = clean_text(job.get("salary", ""))

    result = {
        "salary_status": "Not disclosed - manual review",
        "salary_currency": "Unknown",
        "salary_period": "unknown",
        "estimated_monthly_min_usd": None,
        "estimated_monthly_max_usd": None,
    }

    if not salary:
        return result

    currency = detect_currency(salary)
    period = detect_salary_period(salary)

    result["salary_currency"] = currency
    result["salary_period"] = period

    if currency != "USD":
        result["salary_status"] = (
            "Non-USD or unclear currency - manual review"
        )
        return result

    amounts = parse_salary_amounts(salary)

    if not amounts:
        result["salary_status"] = "Salary format unclear - manual review"
        return result

    if period == "unknown":
        result["salary_status"] = (
            "Payment period unclear - manual review"
        )
        return result

    lowest = min(amounts)
    highest = max(amounts)

    if period == "hourly":
        lowest *= 40 * 52 / 12
        highest *= 40 * 52 / 12

    elif period == "weekly":
        lowest *= 52 / 12
        highest *= 52 / 12

    elif period == "annual":
        lowest /= 12
        highest /= 12

    result["estimated_monthly_min_usd"] = round(lowest, 2)
    result["estimated_monthly_max_usd"] = round(highest, 2)

    if highest < MIN_MONTHLY_SALARY:
        status = "Below monthly target - review opportunity"

    elif lowest > MAX_MONTHLY_SALARY:
        status = "Above monthly target - potentially attractive"

    elif lowest >= MIN_MONTHLY_SALARY and highest <= MAX_MONTHLY_SALARY:
        status = "Within monthly target"

    else:
        status = "Salary range overlaps monthly target"

    result["salary_status"] = (
        f"{status}: estimated ${lowest:,.0f}"
        f"-${highest:,.0f}/month"
    )

    return result


# ---------------------------------------------------------
# COUNTRY ELIGIBILITY
# ---------------------------------------------------------

def check_country_eligibility(job):
    """
    Assess country eligibility using location and description.
    This is a screening aid, not legal or employer confirmation.
    """

    location = clean_text(job.get("location", "")).lower()
    description = clean_text(job.get("description", "")).lower()

    text = location + " " + description

    if not location and not description:
        return "Country eligibility not specified"

    if "pakistan" in location:
        return "Pakistan explicitly listed - verify employer requirements"

    if any(term in location for term in WORLDWIDE_TERMS):
        return "Worldwide stated - verify employer requirements"

    if any(term in text for term in [
        "not available in pakistan",
        "cannot hire in pakistan",
        "no applicants from pakistan",
        "excluding pakistan",
        "pakistan is excluded",
    ]):
        return "Pakistan explicitly excluded - do not assume eligibility"

    if any(term in text for term in RESTRICTION_TERMS):
        return "Possible geographic or work-authorisation restriction - verify"

    if location:
        return (
            f"Advertised location: {location}. "
            "Pakistan eligibility requires verification."
        )

    return "Geographic eligibility unclear - manual verification required"


# ---------------------------------------------------------
# FRESHNESS ASSESSMENT
# ---------------------------------------------------------

def assess_freshness(job):
    """Estimate vacancy age from its publication date."""

    date_value = clean_text(
        job.get("publication_date", "")
        or job.get("pubDate", "")
    )

    if not date_value:
        return "Publication date unavailable"

    try:
        published = datetime.fromisoformat(
            date_value.replace("Z", "+00:00")
        )

        if published.tzinfo is None:
            published = published.replace(tzinfo=timezone.utc)

        age_days = (
            datetime.now(timezone.utc) - published
        ).total_seconds() / 86400

        if age_days < 0:
            return "Publication date is in the future - verify"

        if age_days <= 3:
            return "Very recent - published within 3 days"

        if age_days <= 7:
            return "Recent - published within 7 days"

        if age_days <= 30:
            return "Older listing - verify vacancy status"

        return "Potentially outdated - verify vacancy status"

    except (ValueError, TypeError, OverflowError):
        return "Publication date format unclear"


# ---------------------------------------------------------
# LISTING QUALITY AND RISK FLAGS
# ---------------------------------------------------------

def assess_listing_quality(job):
    """Identify incomplete and potentially suspicious listings."""

    flags = []
    company = clean_text(job.get("company", ""))
    title = clean_text(job.get("title", ""))
    description = clean_text(job.get("description", ""))
    url = clean_text(job.get("url", ""))

    if not company:
        flags.append("Company name missing")

    if not title:
        flags.append("Job title missing")

    if not description or len(description) < 100:
        flags.append("Limited job description")

    if not url.startswith(("https://", "http://")):
        flags.append("Application URL missing or invalid")

    combined = (title + " " + description).lower()

    suspicious_found = [
        term for term in SUSPICIOUS_TERMS
        if term in combined
    ]

    if suspicious_found:
        flags.append(
            "Potential scam indicators: "
            + ", ".join(suspicious_found)
        )

    if not flags:
        return "No obvious quality warning detected", flags

    return "Manual verification recommended", flags


def calculate_quality_score(job):
    """
    Produce a transparent 0-100 listing-quality score.
    This is not a guarantee that an employer is legitimate.
    """

    score = 100

    if not clean_text(job.get("title", "")):
        score -= 20

    if not clean_text(job.get("company", "")):
        score -= 15

    if len(clean_text(job.get("description", ""))) < 100:
        score -= 15

    url = clean_text(job.get("url", ""))

    if not url.startswith(("https://", "http://")):
        score -= 15

    risk_flags = job.get("quality_flags", [])

    if any("scam indicators" in flag.lower() for flag in risk_flags):
        score -= 35

    return max(0, min(100, score))


# ---------------------------------------------------------
# MAIN FILTER
# ---------------------------------------------------------

def filter_jobs(jobs):
    """
    Return relevant remote opportunities.

    Salary and eligibility concerns are flagged rather than
    automatically removing potentially useful opportunities.
    """

    selected_jobs = []

    for original_job in jobs:

        job = deepcopy(original_job)

        if not matches_role(job):
            continue

        if not is_remote(job):
            continue

        job["role_groups"] = get_role_groups(job)

        job["work_arrangement"] = classify_work_arrangement(job)

        salary_result = assess_salary(job)
        job.update(salary_result)

        job["eligibility_status"] = check_country_eligibility(job)

        job["freshness_status"] = assess_freshness(job)

        quality_status, quality_flags = assess_listing_quality(job)

        job["quality_status"] = quality_status
        job["quality_flags"] = quality_flags

        job["quality_score"] = calculate_quality_score(job)

        selected_jobs.append(job)

    # Prioritise stronger listings, without deleting lower-scoring ones.
    selected_jobs.sort(
        key=lambda item: (
            item.get("quality_score", 0),
            item.get("publication_date", ""),
        ),
        reverse=True
    )

    return selected_jobs


# ---------------------------------------------------------
# REPORTING
# ---------------------------------------------------------

def main():

    print("\nREMOTE JOB HUNTER AI")
    print("====================")

    all_jobs = collect_jobs()

    matching_jobs = filter_jobs(all_jobs)

    print("\nCOLLECTION SUMMARY")
    print("------------------")
    print("Total vacancies collected:", len(all_jobs))
    print("Relevant remote vacancies:", len(matching_jobs))

    within_target = sum(
        1 for job in matching_jobs
        if job["salary_status"].startswith("Within monthly target")
    )

    worldwide = sum(
        1 for job in matching_jobs
        if "Worldwide stated" in job["eligibility_status"]
    )

    flagged = sum(
        1 for job in matching_jobs
        if job["quality_flags"]
    )

    print("Jobs within salary target:", within_target)
    print("Worldwide-labelled jobs:", worldwide)
    print("Listings requiring quality review:", flagged)

    for job in matching_jobs:

        print("\n--------------------------------")
        print("Position:", job.get("title"))
        print("Company:", job.get("company"))
        print("Location:", job.get("location"))
        print("Salary:", job.get("salary"))
        print("Salary assessment:", job.get("salary_status"))
        print("Eligibility:", job.get("eligibility_status"))
        print("Freshness:", job.get("freshness_status"))
        print("Quality score:", job.get("quality_score"), "/100")
        print("Quality status:", job.get("quality_status"))
        print("Quality flags:", job.get("quality_flags"))
        print("Role groups:", job.get("role_groups"))
        print("Source:", job.get("source"))
        print("Apply:", job.get("url"))


if __name__ == "__main__":
    main()
