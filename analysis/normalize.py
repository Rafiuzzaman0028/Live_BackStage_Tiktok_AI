#analysis/normalize.py
import re


def parse_int(value: str) -> int:
    """
    Extract integer from strings like:
    '11 day(s)', '0', None
    """
    if not value:
        return 0

    match = re.search(r"\d+", str(value))
    return int(match.group()) if match else 0


def parse_float(value: str) -> float:
    """
    Extract float from strings like:
    '42.19 h', '0 h', None
    """
    if not value:
        return 0.0

    match = re.search(r"\d+(\.\d+)?", str(value))
    return float(match.group()) if match else 0.0


def parse_diamond_progress(value: str) -> tuple[int, int]:
    """
    '598,085/500,000' -> (598085, 500000)
    """
    if not value or "/" not in value:
        return 0, 0

    try:
        earned, target = value.split("/")
        earned = int(earned.replace(",", "").strip())
        target = int(target.replace(",", "").strip())
        return earned, target
    except Exception:
        return 0, 0


def parse_currency(value: str) -> float:
    """
    '$1,450.00' -> 1450.0
    """
    if not value:
        return 0.0

    cleaned = (
        str(value)
        .replace("$", "")
        .replace(",", "")
        .strip()
    )

    try:
        return float(cleaned)
    except ValueError:
        return 0.0
