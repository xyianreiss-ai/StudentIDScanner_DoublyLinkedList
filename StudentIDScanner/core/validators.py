import re
from datetime import datetime

# Student ID format: YYYY-NNNNN-BR-N  e.g. 2025-00123-MN-0
ID_PATTERN = r"\d{4}-\d{5}-[A-Z]{2}-\d"
ID_RE = re.compile(rf"^{ID_PATTERN}$")
ID_FIND_RE = re.compile(rf"(?<![A-Z0-9-])({ID_PATTERN})(?![A-Z0-9-])")

TS_FORMAT = "%Y-%m-%d %H:%M:%S"


def normalize_id(raw):
    return str(raw or "").strip().upper()


def is_valid_student_id(value):
    return bool(ID_RE.fullmatch(normalize_id(value)))


def extract_student_id(raw):
    """Pull a valid student ID out of scanned text (None if there isn't one)."""
    text = normalize_id(raw)
    if ID_RE.fullmatch(text):
        return text
    found = ID_FIND_RE.search(text)
    return found.group(1) if found else None


def clean_text(value, max_len):
    return " ".join(str(value or "").split())[:max_len]


def parse_timestamp(value):
    """Accept 'YYYY-MM-DD HH:MM:SS' or browser datetime-local values. None if blank/invalid."""
    value = str(value or "").strip().replace("T", " ")
    if not value:
        return None
    for fmt in (TS_FORMAT, "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    return None
