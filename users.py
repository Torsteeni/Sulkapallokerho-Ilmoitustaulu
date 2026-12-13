"""Käyttäjien tietokantakyselyt sekä tunnuksen ja salasanan tarkistukset."""
import re

from werkzeug.security import check_password_hash, generate_password_hash

import db
from utils import to_int

USERNAME_MIN, USERNAME_MAX = 3, 20
PASSWORD_MIN, PASSWORD_MAX = 8, 100


def get_roles():
    """Palauttaa kaikki pelitasot."""
    return db.query("SELECT id, status FROM roles ORDER BY id")


def get_user(user_id):
    """Palauttaa käyttäjän id:n perusteella tai None."""
    sql = """
        SELECT u.id, u.username, u.role, r.status AS role_name
        FROM users u
        LEFT JOIN roles r ON r.id = u.role
        WHERE u.id = ?
    """
    result = db.query(sql, [user_id])
    return result[0] if result else None


def get_user_by_username(username):
    """Palauttaa käyttäjän tunnuksen perusteella tai None."""
    sql = """
        SELECT u.id, u.username, u.role, r.status AS role_name
        FROM users u
        LEFT JOIN roles r ON r.id = u.role
        WHERE u.username = ?
    """
    result = db.query(sql, [username])
    return result[0] if result else None


def create_user(username, password, role):
    """Luo käyttäjän ja tallentaa salasanasta vain tiivisteen."""
    db.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        [username, generate_password_hash(password), role]
    )


def check_login(username, password):
    """Palauttaa käyttäjän, jos tunnus ja salasana täsmäävät."""
    if len(username) > USERNAME_MAX or len(password) > PASSWORD_MAX:
        return None

    result = db.query(
        "SELECT id, username, password_hash FROM users WHERE username = ?",
        [username]
    )
    if result and check_password_hash(result[0]["password_hash"], password):
        return result[0]
    return None


def update_role(user_id, role):
    """Päivittää käyttäjän pelitason."""
    db.execute("UPDATE users SET role = ? WHERE id = ?", [role, user_id])


def validate_role(form, roles):
    """Tarkistaa, että valittu pelitaso on olemassa."""
    role = to_int(form.get("role"))
    if role not in {r["id"] for r in roles}:
        return None, ["Valitse pelitaso."]
    return role, []


def validate_registration(form, roles):
    """Tarkistaa rekisteröitymislomakkeen ja palauttaa arvot sekä virheet."""
    errors = []
    username = form.get("username", "").strip()
    password1 = form.get("password1", "")
    password2 = form.get("password2", "")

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

    role, role_errors = validate_role(form, roles)
    errors.extend(role_errors)

    return {"username": username, "password": password1, "role": role}, errors
