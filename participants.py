"""Ilmoittautumisten tietokantakyselyt ja kommentin tarkistus."""
import db

COMMENT_MAX = 200


def get_participants(event_id):
    """Palauttaa tapahtumaan ilmoittautuneet."""
    sql = """
        SELECT p.id, p.user_id, p.comment, u.username, r.status AS role_name
        FROM participants p
        JOIN users u ON p.user_id = u.id
        LEFT JOIN roles r ON u.role = r.id
        WHERE p.event_id = ?
        ORDER BY p.id
    """
    return db.query(sql, [event_id])


def count_participants(event_id):
    """Palauttaa tapahtumaan ilmoittautuneiden määrän."""
    return db.query(
        "SELECT COUNT(*) FROM participants WHERE event_id = ?", [event_id]
    )[0][0]


def is_enrolled(user_id, event_id):
    """Kertoo, onko käyttäjä ilmoittautunut tapahtumaan."""
    result = db.query(
        "SELECT id FROM participants WHERE user_id = ? AND event_id = ?",
        [user_id, event_id]
    )
    return bool(result)


def add_participant(user_id, event_id, comment):
    """Lisää ilmoittautumisen kommentteineen."""
    db.execute(
        "INSERT OR IGNORE INTO participants (user_id, event_id, comment) "
        "VALUES (?, ?, ?)",
        [user_id, event_id, comment or None]
    )


def remove_participant(user_id, event_id):
    """Poistaa käyttäjän ilmoittautumisen."""
    db.execute(
        "DELETE FROM participants WHERE user_id = ? AND event_id = ?",
        [user_id, event_id]
    )


def get_user_enrollments(user_id):
    """Palauttaa tapahtumat, joihin käyttäjä on ilmoittautunut."""
    sql = """
        SELECT e.id, e.title, e.event_date, e.event_time, l.place,
               u.username
        FROM participants p
        JOIN events e ON e.id = p.event_id
        JOIN users u ON u.id = e.user_id
        LEFT JOIN locations l ON l.id = e.location
        WHERE p.user_id = ?
        ORDER BY e.event_date DESC, e.event_time DESC
    """
    return db.query(sql, [user_id])


def validate_comment(form):
    """Tarkistaa ilmoittautumisen kommentin pituuden."""
    comment = form.get("comment", "").strip()
    if len(comment) > COMMENT_MAX:
        message = f"Kommentti saa olla enintään {COMMENT_MAX} merkkiä."
        return comment, [message]
    return comment, []
