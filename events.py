"""Ilmoitusten tietokantakyselyt ja lomakkeen tarkistukset."""
from datetime import date, datetime

import db
from utils import to_int

TITLE_MAX = 100
CONTENT_MAX = 5000
PLAYERS_MIN, PLAYERS_MAX = 2, 20


def get_locations():
    """Palauttaa kaikki tapahtumapaikat."""
    return db.query("SELECT id, place FROM locations ORDER BY id")


def count_events():
    """Palauttaa ilmoitusten kokonaismäärän."""
    return db.query("SELECT COUNT(*) FROM events")[0][0]


def get_events(page, page_size):
    """Palauttaa yhden etusivun sivun ilmoitukset uusimmasta vanhimpaan."""
    sql = """
        SELECT e.id, e.title, e.date, e.event_date, e.event_time,
               e.max_players, u.username, l.place,
               (SELECT COUNT(*) FROM participants p
                WHERE p.event_id = e.id) AS participant_count,
               (e.event_date || ' ' || e.event_time <
                strftime('%Y-%m-%d %H:%M', 'now', 'localtime')) AS is_past,
               (SELECT GROUP_CONCAT(value, ', ')
                FROM (SELECT value FROM event_classes
                      WHERE event_id = e.id ORDER BY id)) AS class_text
        FROM (SELECT * FROM events
              ORDER BY date DESC, id DESC
              LIMIT ? OFFSET ?) e
        JOIN users u ON u.id = e.user_id
        LEFT JOIN locations l ON l.id = e.location
        ORDER BY e.date DESC, e.id DESC
    """
    return db.query(sql, [page_size, (page - 1) * page_size])


def get_event(event_id):
    """Palauttaa yksittäisen ilmoituksen tai None, jos sitä ei ole."""
    sql = """
        SELECT e.id, e.title, e.content, e.date, e.event_date, e.event_time,
               e.max_players, e.location, e.user_id, u.username,
               r.status AS role_name, l.place,
               (e.event_date || ' ' || e.event_time <
                strftime('%Y-%m-%d %H:%M', 'now', 'localtime')) AS is_past
        FROM events e
        JOIN users u ON u.id = e.user_id
        LEFT JOIN roles r ON r.id = u.role
        LEFT JOIN locations l ON l.id = e.location
        WHERE e.id = ?
    """
    result = db.query(sql, [event_id])
    return result[0] if result else None


def get_classes(event_id):
    """Palauttaa ilmoituksen luokittelut sanakirjana."""
    sql = """
        SELECT title, value
        FROM event_classes
        WHERE event_id = ?
        ORDER BY id
    """
    event_classes = {}
    for row in db.query(sql, [event_id]):
        event_classes.setdefault(row["title"], []).append(row["value"])
    return event_classes


def insert_classes(event_id, selected_classes):
    """Tallentaa ilmoitukselle valitut luokittelut."""
    sql = "INSERT INTO event_classes (event_id, title, value) VALUES (?, ?, ?)"
    for class_title, class_value in selected_classes:
        db.execute(sql, [event_id, class_title, class_value])


def add_event(values, user_id, selected_classes):
    """Lisää uuden ilmoituksen luokitteluineen ja palauttaa sen id:n."""
    sql = """
        INSERT INTO events (content, date, user_id, title, location,
                            event_date, event_time, max_players)
        VALUES (?, datetime('now', 'localtime'), ?, ?, ?, ?, ?, ?)
    """
    db.execute(sql, [values["content"], user_id, values["title"],
                     values["location"], values["event_date"],
                     values["event_time"], values["max_players"]])
    event_id = db.last_insert_id()
    insert_classes(event_id, selected_classes)
    return event_id


def update_event(event_id, values, selected_classes):
    """Päivittää ilmoituksen tiedot ja korvaa sen luokittelut."""
    sql = """
        UPDATE events
        SET title = ?, content = ?, location = ?,
            event_date = ?, event_time = ?
        WHERE id = ?
    """
    db.execute(sql, [values["title"], values["content"], values["location"],
                     values["event_date"], values["event_time"], event_id])
    db.execute("DELETE FROM event_classes WHERE event_id = ?", [event_id])
    insert_classes(event_id, selected_classes)


def remove_event(event_id):
    """Poistaa ilmoituksen ja siihen liittyvät tiedot."""
    db.execute("DELETE FROM participants WHERE event_id = ?", [event_id])
    db.execute("DELETE FROM event_classes WHERE event_id = ?", [event_id])
    db.execute("DELETE FROM events WHERE id = ?", [event_id])


def search(start_date, end_date):
    """Hakee ilmoitukset annetulta tapahtumapäivien väliltä."""
    sql = """
        SELECT e.id, e.title, e.date, e.event_date, e.event_time,
               u.username
        FROM events e
        JOIN users u ON u.id = e.user_id
        WHERE e.event_date BETWEEN ? AND ?
        ORDER BY e.event_date, e.event_time
    """
    return db.query(sql, [start_date, end_date])


def get_user_events(user_id):
    """Palauttaa käyttäjän julkaisemat ilmoitukset."""
    sql = """
        SELECT e.id, e.title, e.event_date, e.event_time, l.place,
               (SELECT COUNT(*) FROM participants p
                WHERE p.event_id = e.id) AS participant_count
        FROM events e
        LEFT JOIN locations l ON l.id = e.location
        WHERE e.user_id = ?
        ORDER BY e.event_date DESC, e.event_time DESC
    """
    return db.query(sql, [user_id])


def valid_date(value):
    """Palauttaa päivämäärän, jos muoto on VVVV-KK-PP ja päivä on olemassa."""
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None
    return parsed if parsed.isoformat() == value else None


def valid_time(value):
    """Palauttaa kellonajan, jos muoto on TT:MM ja aika on olemassa."""
    try:
        parsed = datetime.strptime(value, "%H:%M")
    except (ValueError, TypeError):
        return None
    return parsed if parsed.strftime("%H:%M") == value else None


def validate_classes(all_classes, selected_classes):
    """Tarkistaa, että jokaisesta luokittelusta on valittu arvo."""
    errors = []
    for class_title in all_classes:
        if not any(title == class_title for title, _ in selected_classes):
            errors.append(f"Valitse vähintään yksi vaihtoehto: {class_title}.")
    return errors


def validate_date_and_time(event_date, event_time, check_past):
    """Tarkistaa tapahtuman päivämäärän ja kellonajan."""
    errors = []
    parsed_date = valid_date(event_date)
    if not parsed_date:
        errors.append("Päivämäärä on virheellinen.")
    elif check_past and parsed_date < date.today():
        errors.append("Päivämäärä ei voi olla menneisyydessä.")

    if not valid_time(event_time):
        errors.append("Kellonaika on virheellinen.")
    return errors


def validate_event(form, locations, all_classes, selected_classes,
                   is_new=False):
    """Tarkistaa ilmoituslomakkeen ja palauttaa arvot sekä virheet."""
    errors = []
    title = form.get("title", "").strip()
    content = form.get("content", "").strip()
    location = to_int(form.get("location"))

    if not title:
        errors.append("Otsikko puuttuu.")
    elif len(title) > TITLE_MAX:
        errors.append(f"Otsikko saa olla enintään {TITLE_MAX} merkkiä.")

    if len(content) > CONTENT_MAX:
        errors.append(f"Lisätiedot saavat olla enintään {CONTENT_MAX} "
                      "merkkiä.")

    if location not in {loc["id"] for loc in locations}:
        errors.append("Valitse tapahtumapaikka.")
        location = None

    event_date = form.get("event_date", "")
    event_time = form.get("event_time", "")
    errors.extend(validate_classes(all_classes, selected_classes))
    errors.extend(validate_date_and_time(event_date, event_time, is_new))

    values = {"title": title, "content": content, "location": location,
              "event_date": event_date, "event_time": event_time}

    if is_new:
        max_players = to_int(form.get("max_players"))
        if max_players not in range(PLAYERS_MIN, PLAYERS_MAX + 1):
            errors.append(f"Pelaajien määrän pitää olla luku väliltä "
                          f"{PLAYERS_MIN}–{PLAYERS_MAX}.")
        values["max_players"] = max_players

    return values, errors
