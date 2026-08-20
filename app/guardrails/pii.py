"""PII (Personally Identifiable Information) Redaction Utility."""

import re

# Regex patterns for PII detection
EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
)

# 13 to 19 digit credit cards with optional spaces/hyphens
CREDIT_CARD_PATTERN = re.compile(
    r"\b(?:\d[ -]*?){13,19}\b"
)

# Standard international & national phone number formats
PHONE_PATTERN = re.compile(
    r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b"
)


def redact_pii(text: str) -> tuple[str, bool]:
    """
    Redact Email, Phone numbers, and Credit Card numbers from text.

    Returns:
        (redacted_text, was_redacted)
    """
    if not text:
        return text, False

    original = text
    modified = text

    # Redact email addresses
    modified = EMAIL_PATTERN.sub("[EMAIL]", modified)

    # Redact credit card numbers (must look like typical card sequences, length >= 13 digits)
    def card_replacer(match: re.Match[str]) -> str:
        raw = match.group(0)
        digits = re.sub(r"\D", "", raw)
        if 13 <= len(digits) <= 19:
            return "[CARD]"
        return raw

    modified = CREDIT_CARD_PATTERN.sub(card_replacer, modified)

    # Redact phone numbers
    modified = PHONE_PATTERN.sub("[PHONE]", modified)

    was_redacted = modified != original
    return modified, was_redacted
