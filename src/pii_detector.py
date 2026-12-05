
import re

PII_PATTERNS = {
    "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "phone": r"\b\d{10}\b",
    "aadhaar": r"\b\d{12}\b",
    "pan": r"\b[A-Z]{5}\d{4}[A-Z]\b",
    "card_number": r"\b\d{16}\b"
}

# Column names that indicate sensitive information
SENSITIVE_COLUMNS = {
    "full_name": "name",
    "email": "email",
    "phone": "phone",
    "date_of_birth": "date_of_birth",
    "address": "address",
    "aadhaar_number": "aadhaar",
    "pan_number": "pan",
    "account_number": "account_number",
    "card_number": "card_number"
}

def detect_pii_column(column_name):
    """Identify whether a database column contains PII."""
    column_name = column_name.lower()

    if column_name in SENSITIVE_COLUMNS:
        return SENSITIVE_COLUMNS[column_name]

    return None


def detect_pii_value(value):
    """Identify PII patterns inside a text value."""
    if not isinstance(value, str):
        return []

    detected = []

    for pii_type, pattern in PII_PATTERNS.items():
        if re.search(pattern, value):
            detected.append(pii_type)

    return detected


if __name__ == "__main__":
    samples = [
        "Contact: test@example.com",
        "Phone: 9876543210",
        "PAN: ABCDE1234F",
        "Card: 1234567812345678"
    ]

    for sample in samples:
        print(sample, "->", detect_pii_value(sample))
