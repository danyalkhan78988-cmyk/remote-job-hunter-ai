"""
Remote Job Hunter AI
Central job search configuration.
"""

# Preferred job positions
TARGET_ROLES = [
    "executive assistant",
    "virtual assistant",
    "operations assistant",
    "administrative assistant",
]

# Monthly salary target in USD
MIN_MONTHLY_SALARY = 500
MAX_MONTHLY_SALARY = 1000
CURRENCY = "USD"

# Worldwide remote-work preferences
REMOTE_KEYWORDS = [
    "remote",
    "worldwide",
    "work from anywhere",
    "anywhere in the world",
    "work from home",
]

# Country eligibility preferences
PREFERRED_COUNTRIES = [
    "Pakistan",
    "Worldwide",
    "Global",
    "Anywhere",
]

# Do not assume every remote vacancy accepts
# applicants from every country.
CHECK_COUNTRY_ELIGIBILITY = True

# Require human approval before applications
# are submitted.
REQUIRE_HUMAN_APPROVAL = True
