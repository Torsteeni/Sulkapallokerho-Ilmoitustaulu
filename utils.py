from datetime import datetime


def to_int(value):
    try:
        return int(value)
    except (ValueError, TypeError):
        return None


def format_date(value):
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d")
    except (ValueError, TypeError):
        return value
    return f"{parsed.day}.{parsed.month}.{parsed.year}"


def format_datetime(value):
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
    except (ValueError, TypeError):
        return value
    date_text = f"{parsed.day}.{parsed.month}.{parsed.year}"
    return f"{date_text} klo {parsed:%H:%M}"
