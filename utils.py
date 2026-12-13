"""Yleiset apufunktiot."""
from datetime import datetime


def to_int(value):
    """Muuttaa arvon kokonaisluvuksi tai palauttaa None."""
    try:
        return int(value)
    except (ValueError, TypeError):
        return None


def format_date(value):
    """Muotoilee päivämäärän suomalaiseen muotoon (P.K.VVVV)."""
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d")
    except (ValueError, TypeError):
        return value
    return f"{parsed.day}.{parsed.month}.{parsed.year}"


def format_datetime(value):
    """Muotoilee aikaleiman suomalaiseen muotoon."""
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
    except (ValueError, TypeError):
        return value
    date_text = f"{parsed.day}.{parsed.month}.{parsed.year}"
    return f"{date_text} klo {parsed:%H:%M}"
