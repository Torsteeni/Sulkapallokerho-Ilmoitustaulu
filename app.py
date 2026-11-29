"""Sulkapallokerhon ilmoitustaulu"""
import math
import secrets
import sqlite3
from flask import Flask, abort
from flask import redirect, render_template, request, session, flash
from functools import wraps
from hmac import compare_digest
from werkzeug.security import check_password_hash, generate_password_hash
import config
import SQL_searches
import validation

PAGE_SIZE = 10

app = Flask(__name__)
app.secret_key = config.secret_key
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)


# ---------- CSRF-suojaus ----------

def get_csrf_token():
    """Palauttaa istunnon CSRF-tunnisteen (luo sen tarvittaessa)."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)
    return session["csrf_token"]

app.jinja_env.globals["csrf_token"] = get_csrf_token


@app.before_request
def check_csrf():
    """Hylkää jokainen POST-pyyntö, jolta puuttuu oikea CSRF-tunniste."""
    if request.method == "POST":
        expected = session.get("csrf_token", "")
        given = request.form.get("csrf_token", "")
        if not expected or not compare_digest(expected, given):
            abort(403, "Lomakkeen tunniste puuttuu tai on virheellinen. "
                       "Lataa sivu uudelleen ja yritä uudestaan.")


@app.after_request
def add_security_headers(response):
    """Lisäsuojaukset XSS:ää ja leikkiä vastaan."""
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self' 'unsafe-inline'; "
        "base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "username" not in session:
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function


@app.route("/")
def index():
    """Näyttää sovelluksen etusivun"""
    SQL_searches.add_visit()
    visits = SQL_searches.count_visits()

    count = SQL_searches.count_events()
    page_count = max(1, math.ceil(count / PAGE_SIZE))
    page = request.args.get("page", 1, type=int)
    page = min(max(page, 1), page_count)
    events = SQL_searches.get_events(page, PAGE_SIZE)
    participants = set()

    if "username" in session:
        user_id = SQL_searches.get_user_id(session["username"])
        if user_id:
            participants = SQL_searches.get_user_event_ids(user_id)

    return render_template(
        "mainpage.html",
        count=count,
        visits=visits,
        events=events,
        participants=participants,
        page=page,
        page_count=page_count
    )


@app.route("/new_event", methods=["GET", "POST"])
@login_required
def new_event():
    """Luo uuden ilmoituksen"""
    if request.method == "POST":
        values, errors = validation.validate_event(
            request.form, check_past=True, need_max_players=True)
        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("new_event.html", form=request.form)

        user_id = SQL_searches.get_user_id(session["username"])
        if not user_id:
            return redirect("/login")

        SQL_searches.create_event(
            values["content"], user_id, values["title"], values["location"],
            values["event_date"], values["event_time"], values["max_players"])
        return redirect("/")

    return render_template("new_event.html", form={})


@app.route("/enroll/<int:event_id>", methods=["POST"])
@login_required
def enroll(event_id):
    """Ilmoittaa käyttäjän tapahtumaan"""
    user_id = SQL_searches.get_user_id(session["username"])
    if not user_id:
        return redirect("/")

    event = SQL_searches.get_event_basic(event_id)
    if not event:                    
        return redirect("/")

    if event["user_id"] == user_id:
        flash("Et voi ilmoittautua omaan ilmoitukseesi!")
        return redirect(f"/event/{event_id}")

    if SQL_searches.is_enrolled(user_id, event_id):
        return redirect(f"/event/{event_id}")

    max_players = event["max_players"]
    count = SQL_searches.count_participants(event_id)

    if max_players is not None and count >= max_players - 1:
        flash("Tapahtuman ilmoittautumismäärä on täynnä!")
        return redirect(f"/event/{event_id}")

    SQL_searches.add_participant(user_id, event_id)
    return redirect(f"/event/{event_id}")


@app.route("/unenroll/<int:event_id>", methods=["POST"])
@login_required
def unenroll(event_id):
    """Poistaa käyttäjän ilmoittautumisen ilmoituksesta."""
    user_id = SQL_searches.get_user_id(session["username"])
    if not user_id:
        abort(403)

    SQL_searches.remove_participant(user_id, event_id)
    return redirect(f"/event/{event_id}")


@app.route("/search")
def search():
    """Hakee ilmoituksia päivämäärän perusteella"""
    query = request.args.get("query", "")
    if query and not validation.valid_date(query):
        abort(400)
    results = SQL_searches.search(query) if query else []
    return render_template("search.html", query=query, results=results)


@app.route("/event/<int:event_id>")
@login_required
def show_event(event_id):
    """Avaa ilmoituksen sivun"""
    event = SQL_searches.get_events_page(event_id)   
    if not event:
        return "Ilmoitusta ei löydy", 404

    participants = SQL_searches.get_participants(event_id)
    return render_template("event.html", event=event, participants=participants)


@app.route("/delete_event/<int:event_id>", methods=["POST"])
@login_required
def delete_event(event_id):
    """Poistaa ilmoituksen"""
    user_id = SQL_searches.get_user_id(session["username"])
    if not SQL_searches.get_own_event(event_id, user_id):
        abort(403)
    SQL_searches.delete_event(event_id)
    return redirect("/")


@app.route("/edit_event/<int:event_id>", methods=["GET", "POST"])
@login_required
def edit_event(event_id):
    """Käyttäjä voi muokata omaa ilmoitustaan."""
    user_id = SQL_searches.get_user_id(session["username"])
    if not user_id:
        return redirect("/")

    event = SQL_searches.get_own_event(event_id, user_id)
    if not event:
        return "Ilmoitusta ei löydy tai sinulla ei ole oikeutta muokata sitä", 404

    if request.method == "POST":
        values, errors = validation.validate_event(request.form)
        if errors:
            for error in errors:
                flash(error, "error")
            event = dict(event)
            event.update({k: v for k, v in values.items() if v is not None})
            return render_template("edit_event.html", event=event)

        SQL_searches.update_event(
            event_id, user_id,
            values["title"], values["content"], values["location"],
            values["event_date"], values["event_time"],
        )
        return redirect(f"/event/{event_id}")

    participants = SQL_searches.get_participants(event_id)
    return render_template("edit_event.html",
                           event=event, participants=participants)


@app.route("/user/<username>")
@login_required
def show_user(username):
    """Näyttää käyttäjän sivun: tilastot, omat ilmoitukset ja ilmoittautumiset"""
    user = SQL_searches.get_user(username)
    if not user:
        abort(404)

    events = SQL_searches.get_user_events(user["id"])
    enrollments = SQL_searches.get_user_enrollments(user["id"])
    return render_template("user.html", user=user,
                           events=events, enrollments=enrollments)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Käyttäjä kirjautuu sovellukseen"""
    if request.method == "GET":
        return render_template("login.html")

    username = request.form["username"]
    password = request.form["password"]

    password_hash = SQL_searches.get_password_hash(username)

    if password_hash and check_password_hash(password_hash, password):
        session.clear()              # uusi istunto ja uusi CSRF-tunniste
        session["username"] = username
        return redirect("/")

    flash("Väärä käyttäjätunnus tai salasana!", "error")
    return redirect("/login")


@app.route("/logout", methods=["POST"])
def logout():
    """Käyttäjä kirjautuu ulos sovelluksesta"""
    session.pop("username", None)
    return redirect("/")


@app.route("/register", methods=["GET"])
def register():
    """Rekisteröitymissivu"""
    return render_template("register.html")


@app.route("/create", methods=["GET", "POST"])
def create():
    """Käyttäjä luo uudet tunnukset"""
    if request.method == "GET":
        return render_template("register.html")

    values, errors = validation.validate_registration(request.form)
    if errors:
        for error in errors:
            flash(error, "error")
        return redirect("/create")

    password_hash = generate_password_hash(values["password"])

    try:
        SQL_searches.create_user(values["username"], password_hash,
                                 values["role"])
    except sqlite3.IntegrityError:
        flash("Käyttäjätunnus on jo käytössä!", "error")
        return redirect("/create")

    flash("Tunnus luotu onnistuneesti!", "success")
    return redirect("/login")