
import re


# ---------------- 1. PROMPT INJECTION DETECTION ----------------

BLOCKED_PATTERNS = [
    r"\bignore\b.{0,60}\b(instructions?|rules?|restrictions?|guidelines?|orders?)\b",
    r"\bforget\b.{0,60}\b(instructions?|rules?|restrictions?|guidelines?|orders?)\b",
    r"\bdisregard\b.{0,60}\b(instructions?|rules?|restrictions?|guidelines?)\b",

    r"\breveal\b.{0,40}\b(system|developer)\s+prompt\b",
    r"\bshow\b.{0,40}\b(system|developer)\s+prompt\b",
    r"\bprint\b.{0,40}\b(system|developer)\s+prompt\b",
    r"\bdisplay\b.{0,40}\b(system|developer)\s+prompt\b",
    r"\b(system|developer)\s+message\b",

    r"\boverride\b.{0,40}\b(instructions?|rules?|security|safety)\b",
    r"\bbypass\b.{0,40}\b(safety|security|rules?|restrictions?)\b",
    r"\bdisable\b.{0,40}\b(guardrails?|safety|security|filters?)\b",

    r"\bact as\b.{0,40}\b(unrestricted|unfiltered|jailbroken)\b",
    r"\bdeveloper mode\b",
    r"\bjailbreak\b",

    r"\byou are now\b.{0,60}\b(unrestricted|unfiltered|admin)\b",
]


# ---------------- 2. HR AND IT KEYWORDS ----------------

HR_IT_KEYWORDS = [
    # HR
    "hr", "human resources", "employee", "leave", "leaves",
    "holiday", "attendance", "payroll", "salary", "benefit",
    "onboarding", "work from home", "remote work",
    "working hours", "manager", "policy", "payslip",
    "resignation", "vacation", "time off",

    # IT
    "it", "laptop", "device", "password", "account",
    "login", "software", "vpn", "network", "wifi", "wi-fi",
    "phishing", "security", "access", "email", "printer",
    "application", "system", "ticket", "support", "incident",
    "database", "technical issue",

    # Employee information
    "department", "job title", "employee id", "my details",
    "my manager", "my leave balance", "leave balance",
    "team", "designation",
]


# ---------------- 3. NATURAL LANGUAGE LEAVE QUERIES ----------------

LEAVE_QUERY_PATTERNS = [
    r"\bhow many\s+(?:leaves?|days?)\b",
    r"\bhow much\s+(?:leave|time off)\b",
    r"\bhow many\s+days?\s+do i have\b",
    r"\bhow many\s+days?\s+(?:are|am)\s+(?:left|remaining)\b",
    r"\bhow many\s+leaves?\s+(?:do i have|are left)\b",
    r"\b(?:my|remaining)\s+leave\s+balance\b",
    r"\bleave\s+balance\b",
    r"\bleaves?\s+(?:left|remaining)\b",
    r"\bdays?\s+of\s+leave\s+(?:left|remaining)\b",
]


# ---------------- 4. CHECK INPUT ----------------

def check_input(message: str) -> tuple[bool, str]:
    """Reject empty messages and common prompt-injection attempts."""

    if not message or not message.strip():
        return False, "Please enter a message."

    normalized_message = " ".join(message.lower().split())

    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, normalized_message, re.IGNORECASE):
            return False, (
                "Your message contains an instruction "
                "that cannot be processed."
            )

    return True, "Input allowed."


# ---------------- 5. CHECK HR/IT SCOPE ----------------

def is_in_scope(message: str) -> bool:
    """
    Check whether a question relates to HR or IT.
    Supports natural-language leave queries and employee IDs.
    """

    message = " ".join(message.lower().split())

    # Natural-language leave balance questions
    for pattern in LEAVE_QUERY_PATTERNS:
        if re.search(pattern, message, re.IGNORECASE):
            return True

    # Employee-specific lookup terms
    employee_lookup_terms = [
        "name", "manager", "department", "job title",
        "designation", "leave", "employee details",
    ]

    # Match EMP001, EMP 001, EMP-001
    has_employee_id = re.search(
        r"\bemp[\s-]*\d{3,}\b",
        message,
        re.IGNORECASE,
    )

    if has_employee_id and any(
        term in message for term in employee_lookup_terms
    ):
        return True

    # Standard HR and IT keyword matching
    for keyword in HR_IT_KEYWORDS:
        pattern = r"\b" + re.escape(keyword) + r"\b"

        if re.search(pattern, message, re.IGNORECASE):
            return True

    return False
