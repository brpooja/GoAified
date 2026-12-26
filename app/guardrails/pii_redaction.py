
import re


def redact_pii(text: str) -> str:
    """
    Redact common personal information from text,
    including email addresses, phone numbers and Aadhaar numbers.
    """

    # Redact email addresses
    text = re.sub(
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b',
        '[EMAIL REDACTED]',
        text
    )

    # Redact Indian phone numbers
    text = re.sub(
        r'(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)',
        '[PHONE REDACTED]',
        text
    )

    # Redact 12-digit Aadhaar-like numbers
    text = re.sub(
        r'(?<!\d)\d{4}\s?\d{4}\s?\d{4}(?!\d)',
        '[AADHAAR REDACTED]',
        text
    )

    return text
