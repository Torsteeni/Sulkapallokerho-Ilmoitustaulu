import db

#KÄYTTÄJÄT

def get_user_id(username):
    """Palauttaa käyttäjän id:n tai None."""
    result = db.query("SELECT id FROM users WHERE username = ?", [username])
    return result[0]["id"] if result else None

def get_password_hash(username):
    """Palauttaa salasanahashin tai None."""
    result = db.query(
        "SELECT password_hash FROM users WHERE username = ?", [username]
    )
    return result[0]["password_hash"] if result else None

def create_user(username, password_hash, role):
    """Luo käyttäjän. Heittää sqlite3.IntegrityError jos tunnus on varattu."""
    db.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        [username, password_hash, role]
    )

#VIERAILIJAT 

def add_visit():
    db.execute(
        "INSERT INTO visits (visited_at) VALUES (datetime('now', 'localtime'))"
    )

def count_visits():
    return db.query("SELECT COUNT(*) FROM visits")[0][0]

#ILMOITTAUTUMISET

def get_user_event_ids(user_id):
    """Palauttaa joukon tapahtuma-id:itä, joihin käyttäjä on ilmoittautunut."""
    rows = db.query(
        "SELECT event_id FROM participants WHERE user_id = ?", [user_id]
    )
    return {row["event_id"] for row in rows}

def get_participants(event_id):
    """Palauttaa tapahtumaan ilmoittautuneet käyttäjänimineen ja tasoineen."""
    sql = """
        SELECT p.id, p.user_id, p.event_id, u.username, r.status AS role_name
        FROM participants p
        JOIN users u ON p.user_id = u.id
        LEFT JOIN roles r ON u.role = r.id
        WHERE p.event_id = ?
        ORDER BY p.id
    """
    return db.query(sql, [event_id])

def count_participants(event_id):
    result = db.query(
        "SELECT COUNT(*) AS count FROM participants WHERE event_id = ?",
        [event_id]
    )
    return result[0]["count"]

def is_enrolled(user_id, event_id):
    result = db.query(
        "SELECT id FROM participants WHERE user_id = ? AND event_id = ?",
        [user_id, event_id]
    )
    return bool(result)

def add_participant(user_id, event_id):
    db.execute(
        "INSERT OR IGNORE INTO participants (user_id, event_id) VALUES (?, ?)",
        [user_id, event_id]
    )

def remove_participant(user_id, event_id):
    db.execute(
        "DELETE FROM participants WHERE user_id = ? AND event_id = ?",
        [user_id, event_id]
    )

#ILMOITUKSET

def get_event_basic(event_id):
    """Palauttaa max_players ja user_id (omistaja) tai None."""
    result = db.query(
        "SELECT max_players, user_id FROM events WHERE id = ?", [event_id]
    )
    return result[0] if result else None

def get_own_event(event_id, user_id):
    """Palauttaa ilmoituksen vain jos käyttäjä on sen omistaja."""
    result = db.query(
        "SELECT * FROM events WHERE id = ? AND user_id = ?",
        [event_id, user_id]
    )
    return result[0] if result else None

def update_event(event_id, user_id, title, content, location,
                 event_date, event_time):
    sql = """
        UPDATE events
        SET title = ?, content = ?, location = ?,
            event_date = ?, event_time = ?
        WHERE id = ? AND user_id = ?
    """
    db.execute(sql, [title, content, location, event_date, event_time,
                     event_id, user_id])


def count_events():
    """Palauttaa ilmoitusten kokonaismäärän."""
    return db.query("SELECT COUNT(*) FROM events")[0][0]


def get_events(page=1, page_size=10):
    """Palauttaa yhden sivun verran ilmoituksia etusivua varten."""
    sql = """
        SELECT e.id, e.title, e.date, e.event_date, e.event_time,
               e.max_players, u.username, l.place,
               (SELECT COUNT(*) FROM participants p
                WHERE p.event_id = e.id) AS participant_count
        FROM events e
        JOIN users u ON u.id = e.user_id
        LEFT JOIN locations l ON l.id = e.location
        ORDER BY e.date DESC, e.id DESC
        LIMIT ? OFFSET ?
    """
    return db.query(sql, [page_size, (page - 1) * page_size])


def get_events_page(event_id):
    """Palauttaa yhden ilmoituksen kaikki tiedot tai None."""
    sql = """
        SELECT e.id, e.title, e.content, e.date, e.event_date, e.event_time,
               e.max_players, e.user_id, u.username, r.status AS role_name,
               l.place
        FROM events e
        JOIN users u ON u.id = e.user_id
        LEFT JOIN roles r ON r.id = u.role
        LEFT JOIN locations l ON l.id = e.location
        WHERE e.id = ?
    """
    result = db.query(sql, [event_id])
    return result[0] if result else None


def create_event(content, user_id, title, location,
                 event_date, event_time, max_players):
    sql = """
        INSERT INTO events (content, date, user_id, title, location,
                            event_date, event_time, max_players)
        VALUES (?, datetime('now', 'localtime'), ?, ?, ?, ?, ?, ?)
    """
    db.execute(sql, [content, user_id, title, location,
                     event_date, event_time, max_players])


def delete_event(event_id):
    """Poistaa ilmoituksen ja sen ilmoittautumiset."""
    db.execute("DELETE FROM participants WHERE event_id = ?", [event_id])
    db.execute("DELETE FROM events WHERE id = ?", [event_id])


def search(event_date):
    """Hakee ilmoitukset tapahtumapäivän perusteella."""
    sql = """
        SELECT e.id, e.title, e.date, e.event_date, e.event_time,
               u.username
        FROM events e
        JOIN users u ON u.id = e.user_id
        WHERE e.event_date = ?
        ORDER BY e.event_time
    """
    return db.query(sql, [event_date])


#KÄYTTÄJÄSIVU

def get_user(username):
    """Palauttaa käyttäjän id:n, nimen ja tason tai None."""
    sql = """
        SELECT u.id, u.username, r.status AS role_name
        FROM users u
        LEFT JOIN roles r ON r.id = u.role
        WHERE u.username = ?
    """
    result = db.query(sql, [username])
    return result[0] if result else None


def get_user_events(user_id):
    """Palauttaa käyttäjän itse julkaisemat ilmoitukset."""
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