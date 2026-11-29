"""Lomakkeiden syötteiden validointi (palvelinpuoli)."""
import re
from datetime import datetime, date

LOCATIONS = {1, 2, 3}
ROLES = {1, 2, 3}

TITLE_MAX = 100
CONTENT_MAX = 5000
USERNAME_MIN, USERNAME_MAX = 3, 20
PASSWORD_MIN, PASSWORD_MAX = 8, 100
PLAYERS_MIN, PLAYERS_MAX = 2, 20


def valid_date(value):
    """Hyväksyy vain muodon VVVV-KK-PP ja oikean päivämäärän."""
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None
    # hylkää esim. "2026-1-5", joka ei vastaisi tietokannan muotoa
    return parsed if parsed.isoformat() == value else None


def valid_time(value):
    """Hyväksyy vain muodon TT:MM."""
    try:
        parsed = datetime.strptime(value, "%H:%M")
    except (ValueError, TypeError):
        return None
    return parsed if parsed.strftime("%H:%M") == value else None


def to_int(value):
    try:
        return int(value)
    except (ValueError, TypeError):
        return None


def validate_event(form, check_past=False, need_max_players=False):
    """Tarkistaa ilmoituslomakkeen. Palauttaa (arvot, virheet)."""
    errors = []

    title = form.get("title", "").strip()
    content = form.get("content", "").strip()
    location = to_int(form.get("location"))
    event_date = form.get("event_date", "")
    event_time = form.get("event_time", "")

    if not title:
        errors.append("Otsikko puuttuu.")
    elif len(title) > TITLE_MAX:
        errors.append(f"Otsikko saa olla enintään {TITLE_MAX} merkkiä.")

    if len(content) > CONTENT_MAX:
        errors.append(f"Lisätiedot saavat olla enintään {CONTENT_MAX} merkkiä.")

    if location not in LOCATIONS:
        errors.append("Valitse tapahtumapaikka.")
        location = None

    parsed_date = valid_date(event_date)
    if not parsed_date:
        errors.append("Päivämäärä on virheellinen.")
    elif check_past and parsed_date < date.today():
        errors.append("Päivämäärä ei voi olla menneisyydessä.")

    if not valid_time(event_time):
        errors.append("Kellonaika on virheellinen.")

    values = {
        "title": title,
        "content": content,
        "location": location,
        "event_date": event_date,
        "event_time": event_time,
    }

    if need_max_players:
        max_players = to_int(form.get("max_players"))
        if max_players is None or not PLAYERS_MIN <= max_players <= PLAYERS_MAX:
            errors.append(f"Pelaajien määrän pitää olla luku väliltä "
                          f"{PLAYERS_MIN}–{PLAYERS_MAX}.")
        values["max_players"] = max_players

    return values, errors


def validate_registration(form):
    """Tarkistaa rekisteröitymislomakkeen. Palauttaa (arvot, virheet)."""
    errors = []

    username = form.get("username", "").strip()
    password1 = form.get("password1", "")
    password2 = form.get("password2", "")
    role = to_int(form.get("role"))

    if not USERNAME_MIN <= len(username) <= USERNAME_MAX:
        errors.append(f"Tunnuksen pituus pitää olla {USERNAME_MIN}–"
                      f"{USERNAME_MAX} merkkiä.")
    elif not re.fullmatch(r"[\w.-]+", username):
        errors.append("Tunnus saa sisältää vain kirjaimia, numeroita, "
                      "alaviivan, pisteen ja viivan.")

    if not PASSWORD_MIN <= len(password1) <= PASSWORD_MAX:
        errors.append(f"Salasanan pituus pitää olla {PASSWORD_MIN}–"
                      f"{PASSWORD_MAX} merkkiä.")
    elif password1 != password2:
        errors.append("Salasanat eivät täsmää!")

    if role not in ROLES:
        errors.append("Valitse pelitaso.")

    return {"username": username, "password": password1, "role": role}, errors
