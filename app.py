"""
Sovelluksen päämoduuli.

Sisältää sovelluksen reitit ja toiminnallisuudet.
"""
import math
import secrets
import time
import sqlite3
from flask import g
from functools import wraps
from hmac import compare_digest

from flask import (Flask, abort, flash, redirect, render_template, request,
                   session)

import classes
import config
import events
import participants
import users
import utils

PAGE_SIZE = 10

ERROR_MESSAGES = {
    400: "Virheellinen pyyntö.",
    403: "Sinulla ei ole oikeutta tähän toimintoon.",
    404: "Sivua tai ilmoitusta ei löytynyt.",
    405: "Tätä toimintoa ei voi tehdä tällä tavalla.",
}

app = Flask(__name__)
app.secret_key = config.secret_key
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)
app.add_template_filter(utils.format_date, "fi_date")
app.add_template_filter(utils.format_datetime, "fi_datetime")


def login_required(f):
    """Sallii näkymän vain kirjautuneelle käyttäjälle."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function


def get_csrf_token():
    """Palauttaa istunnon CSRF-tunnisteen ja luo sen tarvittaessa."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)
    return session["csrf_token"]


app.jinja_env.globals["csrf_token"] = get_csrf_token


@app.before_request
def check_csrf():
    """Hylkää POST-pyynnön, jos CSRF-tunniste puuttuu tai on väärä."""
    if request.method == "POST":
        expected = session.get("csrf_token", "")
        given = request.form.get("csrf_token", "")
        if not expected or not compare_digest(expected, given):
            abort(403, "Lomakkeen tunniste puuttuu tai on virheellinen. "
                       "Lataa sivu uudelleen ja yritä uudestaan.")

@app.after_request
def add_security_headers(response):
    """Lisää vastaukseen tietoturvaotsikot."""
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self' 'unsafe-inline'; "
        "base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response

@app.errorhandler(400)
@app.errorhandler(403)
@app.errorhandler(404)
@app.errorhandler(405)
def show_error(error):
    """Näyttää virhesivun."""
    message = ERROR_MESSAGES[error.code]
    if error.code == 403 and error.description != type(error).description:
        message = error.description
    return render_template("error.html", code=error.code,
                           message=message), error.code


def parse_classes(all_classes):
    """Lukee lomakkeelta valitut luokittelut ja tarkistaa ne."""
    selected = []
    for entry in request.form.getlist("classes"):
        class_title, separator, class_value = entry.partition(":")
        allowed_values = all_classes.get(class_title, [])
        if not separator or class_value not in allowed_values:
            abort(403)
        if (class_title, class_value) not in selected:
            selected.append((class_title, class_value))
    return selected


def class_keys(selected_classes):
    """Muodostaa valituista luokitteluista joukon lomakkeen esitäytölle."""
    return {f"{title}:{value}" for title, value in selected_classes}


@app.route("/")
def index():
    """Näyttää etusivun ilmoitukset sivutettuna."""
    count = events.count_events()
    page_count = max(1, math.ceil(count / PAGE_SIZE))
    page = request.args.get("page", 1, type=int)
    page = min(max(page, 1), page_count)

    return render_template(
        "mainpage.html",
        count=count,
        events=events.get_events(page, PAGE_SIZE),
        page=page,
        page_count=page_count
    )


@app.route("/new_event", methods=["GET", "POST"])
@login_required
def new_event():
    """Näyttää uuden ilmoituksen lomakkeen ja tallentaa ilmoituksen."""
    locations = events.get_locations()
    all_classes = classes.get_all_classes()

    if request.method == "GET":
        return render_template("new_event.html", locations=locations,
                               all_classes=all_classes, filled={},
                               selected=set())

    selected_classes = parse_classes(all_classes)
    values, errors = events.validate_event(
        request.form, locations, all_classes, selected_classes, is_new=True)

    if errors:
        for error in errors:
            flash(error, "error")
        return render_template("new_event.html", locations=locations,
                               all_classes=all_classes, filled=request.form,
                               selected=class_keys(selected_classes))

    events.add_event(values, session["user_id"], selected_classes)
    return redirect("/")


@app.route("/event/<int:event_id>")
@login_required
def show_event(event_id):
    """Näyttää yksittäisen ilmoituksen."""
    event = events.get_event(event_id)
    if not event:
        abort(404)

    return render_template(
        "event.html",
        event=event,
        event_classes=events.get_classes(event_id),
        participants=participants.get_participants(event_id)
    )


@app.route("/edit_event/<int:event_id>", methods=["GET", "POST"])
@login_required
def edit_event(event_id):
    """Muokkaa ilmoitusta. Vain ilmoituksen tekijä saa muokata."""
    event = events.get_event(event_id)
    if not event:
        abort(404)
    if event["user_id"] != session["user_id"]:
        abort(403)

    locations = events.get_locations()
    all_classes = classes.get_all_classes()

    if request.method == "GET":
        selected = {f"{title}:{value}"
                    for title, values in events.get_classes(event_id).items()
                    for value in values}
        return render_template("edit_event.html", event=event,
                               locations=locations, all_classes=all_classes,
                               filled=dict(event), selected=selected)

    selected_classes = parse_classes(all_classes)
    values, errors = events.validate_event(
        request.form, locations, all_classes, selected_classes)

    if errors:
        for error in errors:
            flash(error, "error")
        return render_template("edit_event.html", event=event,
                               locations=locations, all_classes=all_classes,
                               filled=request.form,
                               selected=class_keys(selected_classes))

    events.update_event(event_id, values, selected_classes)
    return redirect(f"/event/{event_id}")


@app.route("/delete_event/<int:event_id>", methods=["GET", "POST"])
@login_required
def delete_event(event_id):
    """Pyytää vahvistuksen ja poistaa ilmoituksen. Vain tekijä saa poistaa."""
    event = events.get_event(event_id)
    if not event:
        abort(404)
    if event["user_id"] != session["user_id"]:
        abort(403)

    if request.method == "GET":
        return render_template(
            "delete_event.html", event=event,
            participant_count=participants.count_participants(event_id))

    events.remove_event(event_id)
    flash("Ilmoitus poistettu.", "success")
    return redirect("/")


@app.route("/enroll/<int:event_id>", methods=["POST"])
@login_required
def enroll(event_id):
    """Ilmoittaa kirjautuneen käyttäjän tapahtumaan."""
    event = events.get_event(event_id)
    if not event:
        abort(404)

    user_id = session["user_id"]
    if event["user_id"] == user_id:
        flash("Et voi ilmoittautua omaan ilmoitukseesi!", "error")
        return redirect(f"/event/{event_id}")

    if participants.is_enrolled(user_id, event_id):
        return redirect(f"/event/{event_id}")

    if event["is_past"]:
        flash("Tapahtuma on jo ollut, joten siihen ei voi enää "
              "ilmoittautua.", "error")
        return redirect(f"/event/{event_id}")

    max_players = event["max_players"]
    enrolled_count = participants.count_participants(event_id)
    if max_players is not None and enrolled_count >= max_players - 1:
        flash("Tapahtuman ilmoittautumismäärä on täynnä!", "error")
        return redirect(f"/event/{event_id}")

    comment, errors = participants.validate_comment(request.form)
    if errors:
        for error in errors:
            flash(error, "error")
        return redirect(f"/event/{event_id}")

    participants.add_participant(user_id, event_id, comment)
    return redirect(f"/event/{event_id}")


@app.route("/unenroll/<int:event_id>", methods=["POST"])
@login_required
def unenroll(event_id):
    """Peruu käyttäjän ilmoittautumisen tapahtumaan."""
    participants.remove_participant(session["user_id"], event_id)
    return redirect(f"/event/{event_id}")


@app.route("/search")
def search():
    """Hakee ilmoituksia tapahtumapäivän tai aikavälin perusteella."""
    start = request.args.get("start", "")
    end = request.args.get("end", "") or start
    results = []

    if start:
        if not events.valid_date(start) or not events.valid_date(end):
            abort(400)
        if end < start:
            flash("Loppupäivä ei voi olla ennen alkupäivää.", "error")
        else:
            results = events.search(start, end)

    return render_template("search.html", start=start, end=end,
                           results=results)


@app.route("/user/<username>")
@login_required
def show_user(username):
    """Näyttää käyttäjäsivun tilastoineen."""
    user = users.get_user_by_username(username)
    if not user:
        abort(404)

    return render_template(
        "user.html",
        user=user,
        events=events.get_user_events(user["id"]),
        enrollments=participants.get_user_enrollments(user["id"])
    )


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    """Antaa käyttäjän vaihtaa omaa pelitasoaan."""
    user = users.get_user(session["user_id"])
    if not user:
        abort(404)
    roles = users.get_roles()

    if request.method == "GET":
        return render_template("profile.html", user=user, roles=roles,
                               filled={"role": user["role"]})

    role, errors = users.validate_role(request.form, roles)
    if errors:
        for error in errors:
            flash(error, "error")
        return render_template("profile.html", user=user, roles=roles,
                               filled=request.form)

    users.update_role(user["id"], role)
    flash("Taso päivitetty.", "success")
    return redirect(f"/user/{user['username']}")


@app.route("/login", methods=["GET", "POST"])
def login():
    """Näyttää kirjautumislomakkeen ja kirjaa käyttäjän sisään."""
    if request.method == "GET":
        return render_template("login.html")

    user = users.check_login(request.form.get("username", ""),
                             request.form.get("password", ""))
    if user:
        session.clear()
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        return redirect("/")

    flash("Väärä käyttäjätunnus tai salasana!", "error")
    return redirect("/login")


@app.route("/logout", methods=["POST"])
def logout():
    """Kirjaa käyttäjän ulos."""
    session.pop("user_id", None)
    session.pop("username", None)
    return redirect("/")


@app.route("/register")
def register():
    """Näyttää rekisteröitymislomakkeen."""
    return render_template("register.html", roles=users.get_roles(),
                           filled={})


@app.route("/create", methods=["POST"])
def create():
    """Luo uuden käyttäjätunnuksen."""
    roles = users.get_roles()
    values, errors = users.validate_registration(request.form, roles)

    if not errors:
        try:
            users.create_user(values["username"], values["password"],
                              values["role"])
        except sqlite3.IntegrityError:
            errors.append("Käyttäjätunnus on jo käytössä!")

    if errors:
        for error in errors:
            flash(error, "error")
        return render_template("register.html", roles=roles,
                               filled=request.form)

    flash("Tunnus luotu onnistuneesti!", "success")
    return redirect("/login")
