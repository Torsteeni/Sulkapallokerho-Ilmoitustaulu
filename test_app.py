"""Sovelluksen automaattiset testit."""
import os
import re
import sqlite3
import tempfile
import unittest
from pathlib import Path

from flask.testing import FlaskClient

import app as app_module
import utils

SCHEMA = Path(__file__).resolve().parent / "schema.sql"
PASSWORD = "salasana123"
DEFAULT_CLASSES = ["Taitotaso:Aloittelija", "Pelimuoto:Nelinpeli"]


class CsrfClient(FlaskClient):
    """Adds a CSRF token to every POST unless no_csrf=True is given."""

    def post(self, *args, no_csrf=False, **kwargs):
        if not no_csrf:
            with self.session_transaction() as sess:
                token = sess.setdefault("csrf_token", "testtoken")
            data = dict(kwargs.get("data") or {})
            data.setdefault("csrf_token", token)
            kwargs["data"] = data
        return super().post(*args, **kwargs)


app_module.app.test_client_class = CsrfClient


def db_value(sql, params=()):
    """Palauttaa kyselyn ensimmäisen arvon testitietokannasta."""
    con = sqlite3.connect("database.db")
    try:
        return con.execute(sql, params).fetchone()[0]
    finally:
        con.close()


def db_count(table):
    """Palauttaa taulun rivien määrän."""
    return db_value(f"SELECT COUNT(*) FROM {table}")


def db_exec(sql, params=()):
    """Suorittaa kyselyn suoraan testitietokantaan."""
    con = sqlite3.connect("database.db")
    try:
        con.execute(sql, params)
        con.commit()
    finally:
        con.close()


def role_of(username):
    """Palauttaa käyttäjän pelitason id:n."""
    return db_value("SELECT role FROM users WHERE username = ?",
                    [username])


def set_event_date(event_id, event_date):
    """Muuttaa ilmoituksen tapahtumapäivää."""
    db_exec("UPDATE events SET event_date = ? WHERE id = ?",
            [event_date, event_id])


def register(c, username, role="1", password=PASSWORD):
    """Rekisteröi käyttäjän."""
    return c.post("/create", data={"username": username,
                                   "password1": password,
                                   "password2": password, "role": role},
                  follow_redirects=True)


def login(c, username, password=PASSWORD):
    """Kirjaa käyttäjän sisään."""
    return c.post("/login", data={"username": username,
                                  "password": password},
                  follow_redirects=True)


def make_user(name, role="1"):
    """Luo ja kirjaa sisään käyttäjän ja palauttaa tämän selaimen."""
    c = app_module.app.test_client()
    register(c, name, role)
    login(c, name)
    return c


def event_data(**overrides):
    """Palauttaa ilmoituslomakkeen oletusarvot, joita voi ylikirjoittaa."""
    data = {"title": "Peli", "content": "Kuvaus", "location": "1",
            "event_date": "2099-12-01", "event_time": "18:00",
            "max_players": "4", "classes": list(DEFAULT_CLASSES)}
    data.update(overrides)
    return data


def page(r):
    """Palauttaa vastauksen HTML-tekstinä."""
    return r.get_data(as_text=True)


class AppTestCase(unittest.TestCase):
    """Testien pohja: luo jokaiselle testille tyhjän tietokannan."""
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        old_cwd = os.getcwd()
        os.chdir(tmp.name)
        self.addCleanup(os.chdir, old_cwd)

        con = sqlite3.connect("database.db")
        con.executescript(SCHEMA.read_text(encoding="utf-8"))
        con.close()

        app_module.app.config["TESTING"] = True
        self.client = app_module.app.test_client()


class UserTestCase(AppTestCase):
    """Testien pohja, jossa on valmiiksi kaksi kirjautunutta käyttäjää."""
    def setUp(self):
        super().setUp()
        self.alice = make_user("alice", "1")
        self.bob = make_user("bob", "2")


class AuthTests(AppTestCase):
    """Rekisteröitymisen ja kirjautumisen testit."""
    def test_register_ok(self):
        """Rekisteröityminen onnistuu."""
        register(self.client, "alice")
        self.assertEqual(db_count("users"), 1)

    def test_register_success_message_on_login_page(self):
        """Onnistumisviesti näkyy kirjautumissivulla."""
        r = register(self.client, "alice")
        self.assertIn("Tunnus luotu onnistuneesti", page(r))
        self.assertIn("Kirjautuminen", page(r))

    def test_register_duplicate_username(self):
        """Samaa tunnusta ei voi rekisteröidä kahdesti."""
        register(self.client, "alice")
        r = register(self.client, "alice")
        self.assertEqual(db_count("users"), 1)
        self.assertIn("jo käytössä", page(r))

    def test_register_invalid(self):
        """Virheelliset rekisteröitymistiedot hylätään."""
        base = {"username": "alice", "password1": PASSWORD,
                "password2": PASSWORD, "role": "1"}
        bad = [
            dict(base, username="ab"),
            dict(base, username="a b!"),
            dict(base, password1="lyhyt", password2="lyhyt"),
            dict(base, password2="eri12345"),
            dict(base, role="9"),
        ]
        for data in bad:
            with self.subTest(data=data):
                self.client.post("/create", data=data)
                self.assertEqual(db_count("users"), 0)

    def test_register_error_keeps_input(self):
        """Virhetilanteessa syötetyt tiedot säilyvät lomakkeella."""
        r = self.client.post("/create", data={"username": "pekka",
                                              "password1": PASSWORD,
                                              "password2": "eri12345",
                                              "role": "2"})
        html = page(r)
        self.assertIn("Salasanat eivät täsmää", html)
        self.assertIn('value="pekka"', html)
        self.assertRegex(html, r'value="2"\s+required\s+checked')
        self.assertNotIn(PASSWORD, html)

    def test_roles_come_from_database(self):
        """Pelitasot haetaan tietokannasta."""
        db_exec("INSERT INTO roles (status) VALUES ('Ammattilainen')")
        self.assertIn("Ammattilainen", page(self.client.get("/register")))
        new_role = db_value(
            "SELECT id FROM roles WHERE status = 'Ammattilainen'")
        register(self.client, "pro", role=str(new_role))
        self.assertEqual(role_of("pro"), new_role)

    def test_password_is_hashed(self):
        """Salasanaa ei tallenneta selkotekstinä."""
        register(self.client, "alice")
        stored = db_value("SELECT password_hash FROM users")
        self.assertNotEqual(stored, PASSWORD)

    def test_login_wrong_password(self):
        """Väärä salasana ei kirjaa sisään."""
        register(self.client, "alice")
        r = login(self.client, "alice", "vaara-salasana")
        self.assertIn("Väärä käyttäjätunnus tai salasana", page(r))
        self.assertEqual(self.client.get("/new_event").status_code, 302)

    def test_login_with_oversized_input_fails_cleanly(self):
        """Liian pitkä syöte kirjautumisessa epäonnistuu siististi."""
        register(self.client, "alice")
        r = login(self.client, "alice", "x" * 10000)
        self.assertEqual(r.status_code, 200)
        self.assertIn("Väärä käyttäjätunnus tai salasana", page(r))
        self.assertEqual(self.client.get("/new_event").status_code, 302)

    def test_login_required_redirects(self):
        """Kirjautumaton käyttäjä ohjataan kirjautumissivulle."""
        r = self.client.get("/new_event")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].endswith("/login"))

    def test_logout(self):
        """Uloskirjautuminen toimii."""
        c = make_user("alice")
        self.assertEqual(c.get("/new_event").status_code, 200)
        c.post("/logout")
        self.assertEqual(c.get("/new_event").status_code, 302)

    def test_logout_not_possible_with_get(self):
        """Uloskirjautuminen ei onnistu GET-pyynnöllä."""
        c = make_user("alice")
        self.assertEqual(c.get("/logout").status_code, 405)
        self.assertEqual(c.get("/new_event").status_code, 200)


class NavigationAndErrorPageTests(UserTestCase):
    """Navigaation ja virhesivujen testit."""
    def test_logged_in_navigation(self):
        """Kirjautuneen käyttäjän navigaatio näkyy."""
        html = page(self.alice.get("/"))
        for expected in ('href="/new_event"', 'href="/user/alice"',
                         'action="/logout"', "Kirjaudu ulos"):
            with self.subTest(expected=expected):
                self.assertIn(expected, html)

    def test_logged_out_navigation(self):
        """Kirjautumattoman käyttäjän navigaatio näkyy."""
        html = page(self.client.get("/"))
        self.assertIn('href="/login"', html)
        self.assertIn('href="/register"', html)
        self.assertNotIn("/new_event", html)

    def test_navigation_on_every_page(self):
        """Navigaatio näkyy jokaisella sivulla."""
        self.alice.post("/new_event", data=event_data())
        for url in ("/new_event", "/event/1", "/edit_event/1", "/user/alice",
                    "/profile", "/search?start=2099-12-01"):
            with self.subTest(url=url):
                self.assertIn('class="nav"', page(self.alice.get(url)))

    def test_new_event_not_next_to_search_form(self):
        """Uusi ilmoitus -linkki ei ole hakulomakkeen vieressä."""
        html = page(self.alice.get("/"))
        search_form = html[html.index('action="/search"'):]
        search_form = search_form[:search_form.index("</form>")]
        self.assertNotIn("Uusi ilmoitus", search_form)

    def test_custom_404_page(self):
        """Oma 404-sivu näkyy."""
        r = self.alice.get("/event/999")
        self.assertEqual(r.status_code, 404)
        self.assertIn("ei löytynyt", page(r))
        self.assertIn('class="nav"', page(r))

    def test_custom_403_page(self):
        """Oma 403-sivu näkyy."""
        self.alice.post("/new_event", data=event_data())
        r = self.bob.post("/delete_event/1")
        self.assertEqual(r.status_code, 403)
        self.assertIn("ei ole oikeutta", page(r))

    def test_custom_400_and_405_pages(self):
        """Omat 400- ja 405-sivut näkyvät."""
        r = self.alice.get("/search?start=x")
        self.assertIn("Virheellinen pyyntö", page(r))
        self.assertEqual(self.alice.get("/create").status_code, 405)

    def test_visit_counter_removed(self):
        """Vierailulaskuria ei enää ole."""
        self.assertNotIn("vierailtu", page(self.alice.get("/")))


class EventTests(UserTestCase):
    """Ilmoitusten luomisen testit."""
    def test_create_event(self):
        """Ilmoituksen luominen onnistuu."""
        r = self.alice.post("/new_event",
                            data=event_data(title="  Iltapeli  "))
        self.assertEqual(r.status_code, 302)
        self.assertEqual(db_count("events"), 1)
        self.assertEqual(db_value("SELECT title FROM events"), "Iltapeli")
        self.assertIn("Iltapeli", page(self.alice.get("/")))

    def test_create_event_invalid(self):
        """Virheelliset ilmoitustiedot hylätään."""
        overrides = [
            {"max_players": "abc"}, {"max_players": "1"},
            {"max_players": "99"}, {"location": "7"},
            {"event_date": "2026-13-45"}, {"event_date": "2099-1-5"},
            {"event_date": "2020-01-01"},
            {"event_time": "25:99"}, {"title": "   "},
            {"title": "x" * 101}, {"content": "x" * 5001},
            {"classes": []},
            {"classes": ["Taitotaso:Aloittelija"]},
        ]
        for o in overrides:
            with self.subTest(override=o):
                r = self.alice.post("/new_event", data=event_data(**o))
                self.assertEqual(r.status_code, 200)
                self.assertEqual(db_count("events"), 0)

    def test_invalid_form_keeps_user_input(self):
        """Virhetilanteessa ilmoituslomakkeen tiedot säilyvät."""
        r = self.alice.post("/new_event", data=event_data(
            title="x" * 101, content="Pitkä kuvaus",
            classes=["Taitotaso:Keskitaso", "Pelimuoto:Turnaus"]))
        html = page(r)
        self.assertIn("Pitkä kuvaus", html)
        self.assertIn('value="2099-12-01"', html)
        self.assertRegex(html, r'value="Taitotaso:Keskitaso"\s+checked')
        self.assertRegex(html, r'value="Pelimuoto:Turnaus"\s+checked')

    def test_anonymous_cannot_open_event_page(self):
        """Kirjautumaton käyttäjä ei näe ilmoitussivua."""
        self.alice.post("/new_event", data=event_data())
        self.assertEqual(self.client.get("/event/1").status_code, 302)

    def test_anonymous_sees_titles_without_links(self):
        """Kirjautumaton käyttäjä näkee otsikot ilman linkkejä."""
        self.alice.post("/new_event", data=event_data(title="Julkinen"))
        html = page(self.client.get("/"))
        self.assertIn("Julkinen", html)
        self.assertNotIn("/event/", html)


class ClassificationTests(UserTestCase):
    """Luokittelujen testit."""
    def test_form_lists_classes_from_database(self):
        """Lomake näyttää luokittelut tietokannasta."""
        html = page(self.alice.get("/new_event"))
        for text in ("Taitotaso", "Pelimuoto", "Aloittelija", "Turnaus",
                     "Kumpula Unisport"):
            with self.subTest(text=text):
                self.assertIn(text, html)

    def test_new_location_and_class_value_are_offered_and_accepted(self):
        """Uusi paikka ja luokka tarjotaan ja hyväksytään."""
        db_exec("INSERT INTO locations (place) VALUES ('Uusi halli')")
        db_exec("INSERT INTO classes (title, value) "
                "VALUES ('Taitotaso', 'Mestari')")
        html = page(self.alice.get("/new_event"))
        self.assertIn("Uusi halli", html)
        self.assertIn("Mestari", html)

        new_location = db_value(
            "SELECT id FROM locations WHERE place = 'Uusi halli'")
        r = self.alice.post("/new_event", data=event_data(
            location=str(new_location),
            classes=["Taitotaso:Mestari", "Pelimuoto:Nelinpeli"]))
        self.assertEqual(r.status_code, 302)
        self.assertEqual(db_value("SELECT location FROM events"), new_location)
        self.assertIn("Mestari", page(self.alice.get("/event/1")))
        self.assertIn("Uusi halli", page(self.alice.get("/event/1")))

    def test_new_classification_is_required_and_offered(self):
        """Uusi luokittelu on pakollinen ja tarjolla."""
        db_exec("INSERT INTO classes (title, value) "
                "VALUES ('Varusteet', 'Mailat')")
        self.assertIn("Varusteet", page(self.alice.get("/new_event")))

        r = self.alice.post("/new_event", data=event_data())
        self.assertEqual(r.status_code, 200)
        self.assertIn("Valitse vähintään yksi vaihtoehto: Varusteet",
                      page(r))
        self.assertEqual(db_count("events"), 0)

        r = self.alice.post("/new_event", data=event_data(
            classes=DEFAULT_CLASSES + ["Varusteet:Mailat"]))
        self.assertEqual(r.status_code, 302)

    def test_multiple_values_per_classification(self):
        """Luokittelusta voi valita useita arvoja."""
        self.alice.post("/new_event", data=event_data(classes=[
            "Taitotaso:Aloittelija", "Taitotaso:Keskitaso",
            "Pelimuoto:Nelinpeli"]))
        self.assertEqual(db_count("event_classes"), 3)
        html = page(self.alice.get("/event/1"))
        self.assertIn("Taitotaso: Aloittelija, Keskitaso", html)
        self.assertIn("Pelimuoto: Nelinpeli", html)
        self.assertIn("Aloittelija, Keskitaso, Nelinpeli",
                      page(self.alice.get("/")))

    def test_unknown_class_value_is_rejected(self):
        """Tuntematon luokka-arvo hylätään."""
        for bad in ("Taitotaso:Olematon", "Olematon:Aloittelija", "rikki"):
            with self.subTest(bad=bad):
                r = self.alice.post("/new_event", data=event_data(
                    classes=DEFAULT_CLASSES + [bad]))
                self.assertEqual(r.status_code, 403)
                self.assertEqual(db_count("events"), 0)

    def test_edit_prefills_and_replaces_classes(self):
        """Muokkaus esitäyttää ja korvaa luokittelut."""
        self.alice.post("/new_event", data=event_data(
            classes=["Taitotaso:Aloittelija", "Pelimuoto:Nelinpeli"]))

        html = page(self.alice.get("/edit_event/1"))
        self.assertRegex(html, r'value="Taitotaso:Aloittelija"\s+checked')
        self.assertNotRegex(html, r'value="Taitotaso:Edistynyt"\s+checked')

        self.alice.post("/edit_event/1", data=event_data(
            classes=["Taitotaso:Edistynyt", "Pelimuoto:Turnaus"]))

        con = sqlite3.connect("database.db")
        try:
            values = con.execute(
                "SELECT value FROM event_classes"
            ).fetchall()
        finally:
            con.close()

        self.assertEqual(
            {v[0] for v in values},
            {"Edistynyt", "Turnaus"}
        )


class EnrollTests(UserTestCase):
    """Ilmoittautumisen testit."""
    def setUp(self):
        super().setUp()
        self.alice.post("/new_event", data=event_data())

    def test_enroll_and_cancel(self):
        """Ilmoittautuminen ja sen peruminen toimivat."""
        self.bob.post("/enroll/1")
        self.assertEqual(db_count("participants"), 1)
        html = page(self.bob.get("/event/1"))
        self.assertIn("Peru ilmoittautuminen", html)
        self.assertNotIn(">Poistu<", html)

        self.bob.post("/unenroll/1")
        self.assertEqual(db_count("participants"), 0)
        self.assertIn("Ilmoittaudu", page(self.bob.get("/event/1")))

    def test_enroll_with_comment_is_shown(self):
        """Ilmoittautumisen kommentti näkyy."""
        self.bob.post("/enroll/1", data={"comment": "Tuon omat mailat"})
        self.assertEqual(db_value("SELECT comment FROM participants"),
                         "Tuon omat mailat")
        self.assertIn("Tuon omat mailat", page(self.alice.get("/event/1")))

    def test_empty_comment_is_optional(self):
        """Tyhjä kommentti sallitaan."""
        self.bob.post("/enroll/1", data={"comment": "   "})
        self.assertEqual(db_count("participants"), 1)
        self.assertIsNone(db_value("SELECT comment FROM participants"))

    def test_too_long_comment_is_rejected(self):
        """Liian pitkä kommentti hylätään."""
        r = self.bob.post("/enroll/1", data={"comment": "x" * 201},
                          follow_redirects=True)
        self.assertEqual(db_count("participants"), 0)
        self.assertIn("Kommentti saa olla enintään", page(r))

    def test_cannot_enroll_twice(self):
        """Samaan tapahtumaan ei voi ilmoittautua kahdesti."""
        self.bob.post("/enroll/1")
        self.bob.post("/enroll/1")
        self.assertEqual(db_count("participants"), 1)

    def test_cannot_enroll_to_own_event(self):
        """Omaan ilmoitukseen ei voi ilmoittautua."""
        self.alice.post("/enroll/1")
        self.assertEqual(db_count("participants"), 0)

    def test_enroll_to_missing_event_is_404(self):
        """Puuttuvaan tapahtumaan ilmoittautuminen antaa 404."""
        self.assertEqual(self.bob.post("/enroll/999").status_code, 404)

    def test_event_full_counts_organizer(self):
        """Täyttymisessä ilmoittaja lasketaan mukaan."""
        carol = make_user("carol", "3")
        self.alice.post("/new_event", data=event_data(max_players="2"))
        self.bob.post("/enroll/2")
        carol.post("/enroll/2")
        self.assertEqual(db_count("participants"), 1)
        self.assertIn("Ilmoittautuminen täynnä", page(carol.get("/event/2")))
        self.assertIn("Tapahtuma on täynnä", page(carol.get("/")))


class OwnershipTests(UserTestCase):
    """Ilmoituksen omistajuuden testit."""
    def setUp(self):
        super().setUp()
        self.alice.post("/new_event", data=event_data())

    def test_edit_own_event(self):
        """Oman ilmoituksen muokkaus onnistuu."""
        r = self.alice.post("/edit_event/1", data=event_data(title="Uusi"))
        self.assertEqual(r.status_code, 302)
        self.assertEqual(db_value("SELECT title FROM events"), "Uusi")

    def test_edit_invalid_shows_error_and_keeps_input(self):
        """Virheellinen muokkaus näyttää virheen ja säilyttää syötteen."""
        r = self.alice.post("/edit_event/1", data=event_data(
            event_time="99:99", title="Muokattu otsikko"))
        self.assertEqual(r.status_code, 200)
        self.assertIn("Kellonaika on virheellinen", page(r))
        self.assertIn("Muokattu otsikko", page(r))
        self.assertEqual(db_value("SELECT event_time FROM events"), "18:00")

    def test_cannot_edit_others_event(self):
        """Toisen ilmoitusta ei voi muokata."""
        self.assertEqual(self.bob.get("/edit_event/1").status_code, 403)
        self.assertEqual(self.bob.post("/edit_event/1",
                         data=event_data(title="Hakkeroitu")).status_code, 403)
        self.assertEqual(db_value("SELECT title FROM events"), "Peli")

    def test_cannot_delete_others_event(self):
        """Toisen ilmoitusta ei voi poistaa."""
        self.assertEqual(self.bob.post("/delete_event/1").status_code, 403)
        self.assertEqual(db_count("events"), 1)

    def test_delete_missing_event_is_404(self):
        """Puuttuvan ilmoituksen poisto antaa 404."""
        self.assertEqual(self.alice.post("/delete_event/999").status_code, 404)

    def test_delete_removes_event_participants_and_classes(self):
        """Poisto poistaa myös ilmoittautumiset ja luokittelut."""
        self.bob.post("/enroll/1")
        self.assertEqual(self.alice.post("/delete_event/1").status_code, 302)
        self.assertEqual(db_count("events"), 0)
        self.assertEqual(db_count("participants"), 0)
        self.assertEqual(db_count("event_classes"), 0)


class SearchAndUserPageTests(UserTestCase):
    """Haun ja käyttäjäsivun testit."""
    def test_search_by_date(self):
        """Haku päivämäärällä toimii."""
        self.alice.post("/new_event", data=event_data(
            title="Joulupeli", event_date="2099-12-24"))
        found = page(self.alice.get("/search?start=2099-12-24"))
        other = page(self.alice.get("/search?start=2099-12-25"))
        self.assertIn("Joulupeli", found)
        self.assertNotIn("Joulupeli", other)

    def test_search_invalid_date(self):
        """Virheellinen hakupäivä antaa 400."""
        r = self.alice.get("/search?start=roskaa")
        self.assertEqual(r.status_code, 400)

    def test_user_page_stats(self):
        """Käyttäjäsivun tilastot ovat oikein."""
        self.alice.post("/new_event", data=event_data(title="Alicen peli"))
        self.alice.post("/new_event", data=event_data(title="Alicen toinen"))
        self.bob.post("/enroll/1")

        html = page(self.alice.get("/user/alice"))
        self.assertIn("Julkaistuja ilmoituksia: 2", html)
        self.assertIn("ilmoittautunut: 0", html)

        html = page(self.bob.get("/user/bob"))
        self.assertIn("Julkaistuja ilmoituksia: 0", html)
        self.assertIn("ilmoittautunut: 1", html)
        self.assertIn("Alicen peli", html)

    def test_user_page_unknown_user(self):
        """Tuntematon käyttäjä antaa 404."""
        self.assertEqual(self.alice.get("/user/ei_ole").status_code, 404)

    def test_user_page_requires_login(self):
        """Käyttäjäsivu vaatii kirjautumisen."""
        self.assertEqual(self.client.get("/user/alice").status_code, 302)

    def test_change_link_only_on_own_page(self):
        """Tasonvaihtolinkki näkyy vain omalla sivulla."""
        self.assertIn("/profile", page(self.alice.get("/user/alice")))
        self.assertNotIn("/profile", page(self.alice.get("/user/bob")))


class ProfileTests(UserTestCase):
    """Pelitason vaihtamisen testit."""
    def test_change_own_role(self):
        """Oman pelitason vaihto onnistuu."""
        r = self.alice.post("/profile", data={"role": "3"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(role_of("alice"), 3)
        self.assertIn("Edistynyt pelaaja", page(self.alice.get("/user/alice")))

    def test_current_role_is_preselected(self):
        """Nykyinen pelitaso on esivalittuna."""
        html = page(self.alice.get("/profile"))
        self.assertRegex(html, r'value="1"\s+required\s+checked')

    def test_invalid_role_is_rejected(self):
        """Virheellinen pelitaso hylätään."""
        for bad in ("9", "abc", ""):
            with self.subTest(role=bad):
                r = self.alice.post("/profile", data={"role": bad})
                self.assertEqual(r.status_code, 200)
                self.assertEqual(role_of("alice"), 1)

    def test_profile_requires_login(self):
        """Profiilisivu vaatii kirjautumisen."""
        self.assertEqual(self.client.get("/profile").status_code, 302)


class PastEventTests(UserTestCase):
    """Menneiden tapahtumien testit."""
    def setUp(self):
        super().setUp()
        self.alice.post("/new_event", data=event_data())

    def test_cannot_enroll_to_past_event(self):
        """Menneeseen tapahtumaan ei voi ilmoittautua."""
        set_event_date(1, "2020-01-01")
        r = self.bob.post("/enroll/1", follow_redirects=True)
        self.assertEqual(db_count("participants"), 0)
        self.assertIn("ei voi enää ilmoittautua", page(r))

    def test_past_event_page_has_no_enroll_form(self):
        """Menneellä tapahtumalla ei ole ilmoittautumislomaketta."""
        set_event_date(1, "2020-01-01")
        html = page(self.bob.get("/event/1"))
        self.assertIn("Tapahtuma on jo ollut", html)
        self.assertNotIn('action="/enroll/1"', html)

    def test_past_event_has_no_cancel_button(self):
        """Menneellä tapahtumalla ei ole perumispainiketta."""
        self.bob.post("/enroll/1")
        set_event_date(1, "2020-01-01")
        self.assertNotIn("Peru ilmoittautuminen",
                         page(self.bob.get("/event/1")))

    def test_main_page_marks_past_event(self):
        """Etusivu merkitsee menneen tapahtuman."""
        set_event_date(1, "2020-01-01")
        self.assertIn("Tapahtuma on jo ollut", page(self.alice.get("/")))

    def test_future_event_can_still_be_enrolled(self):
        """Tulevaan tapahtumaan voi ilmoittautua."""
        self.bob.post("/enroll/1")
        self.assertEqual(db_count("participants"), 1)
        self.assertIn("vielä tilaa", page(self.bob.get("/")))


class DeleteConfirmationTests(UserTestCase):
    """Poiston vahvistussivun testit."""
    def setUp(self):
        super().setUp()
        self.alice.post("/new_event", data=event_data(title="Poistettava"))

    def test_get_asks_for_confirmation_and_deletes_nothing(self):
        """GET kysyy vahvistusta eikä poista mitään."""
        r = self.alice.get("/delete_event/1")
        self.assertEqual(r.status_code, 200)
        self.assertIn("Haluatko varmasti", page(r))
        self.assertIn("Poistettava", page(r))
        self.assertEqual(db_count("events"), 1)

    def test_event_page_links_to_confirmation(self):
        """Ilmoitussivu linkittää vahvistussivulle."""
        html = page(self.alice.get("/event/1"))
        self.assertIn('href="/delete_event/1"', html)
        self.assertNotIn('action="/delete_event/1"', html)

    def test_confirmation_page_has_cancel_link(self):
        """Vahvistussivulla on peruutuslinkki."""
        html = page(self.alice.get("/delete_event/1"))
        self.assertIn('href="/event/1"', html)
        self.assertIn("Peruuta", html)

    def test_confirmed_post_deletes_and_shows_message(self):
        """Vahvistettu POST poistaa ja näyttää viestin."""
        r = self.alice.post("/delete_event/1", follow_redirects=True)
        self.assertEqual(db_count("events"), 0)
        self.assertIn("Ilmoitus poistettu", page(r))

    def test_confirmation_shows_enrollment_count(self):
        """Vahvistussivu näyttää ilmoittautuneiden määrän."""
        self.bob.post("/enroll/1")
        self.assertIn("Ilmoittautuneita: 1",
                      page(self.alice.get("/delete_event/1")))

    def test_confirmation_page_forbidden_for_others(self):
        """Vahvistussivu on kielletty muilta."""
        self.assertEqual(self.bob.get("/delete_event/1").status_code, 403)
        self.assertEqual(db_count("events"), 1)

    def test_confirmation_page_missing_event(self):
        """Vahvistussivu puuttuvalle ilmoitukselle antaa 404."""
        self.assertEqual(self.alice.get("/delete_event/999").status_code, 404)

    def test_confirmation_page_requires_login(self):
        """Vahvistussivu vaatii kirjautumisen."""
        self.assertEqual(self.client.get("/delete_event/1").status_code, 302)


class DateFormatTests(UserTestCase):
    """Päivämäärien muotoilun testit."""
    def test_format_date(self):
        """Päivämäärä muotoillaan suomalaiseksi."""
        self.assertEqual(utils.format_date("2026-11-10"), "10.11.2026")
        self.assertEqual(utils.format_date("2026-12-01"), "1.12.2026")

    def test_format_date_leaves_invalid_values_alone(self):
        """Virheelliset päivämäärät jätetään ennalleen."""
        self.assertEqual(utils.format_date("not a date"), "not a date")
        self.assertIsNone(utils.format_date(None))

    def test_format_datetime(self):
        """Aikaleima muotoillaan suomalaiseksi."""
        self.assertEqual(utils.format_datetime("2026-11-10 09:05:00"),
                         "10.11.2026 klo 09:05")
        self.assertEqual(utils.format_datetime("x"), "x")

    def test_pages_show_finnish_dates(self):
        """Sivut näyttävät päivämäärät suomalaisessa muodossa."""
        self.alice.post("/new_event", data=event_data())
        for url in ("/", "/event/1", "/search?start=2099-12-01",
                    "/user/alice"):
            with self.subTest(url=url):
                html = page(self.alice.get(url))
                self.assertIn("1.12.2099", html)
                self.assertNotIn("2099-12-01</", html)
                self.assertNotIn(" 2099-12-01 ", html)

    def test_forms_keep_iso_dates_for_date_inputs(self):
        """Lomakkeet käyttävät ISO-päivämääriä."""
        self.alice.post("/new_event", data=event_data())
        html = page(self.alice.get("/edit_event/1"))
        self.assertIn('value="2099-12-01"', html)


class SearchRangeTests(UserTestCase):
    """Aikavälihaun testit."""
    def setUp(self):
        super().setUp()
        for name, day in (("A", "01"), ("B", "02"), ("C", "03"), ("D", "05")):
            self.alice.post("/new_event", data=event_data(
                title=f"Hakutesti {name}", event_date=f"2099-12-{day}"))

    def test_range_is_inclusive(self):
        """Aikaväli sisältää alku- ja loppupäivän."""
        html = page(self.alice.get(
            "/search?start=2099-12-02&end=2099-12-03"))
        self.assertIn("Hakutesti B", html)
        self.assertIn("Hakutesti C", html)
        self.assertNotIn("Hakutesti A", html)
        self.assertNotIn("Hakutesti D", html)

    def test_results_are_ordered_by_date(self):
        """Tulokset on järjestetty päivämäärän mukaan."""
        html = page(self.alice.get(
            "/search?start=2099-12-01&end=2099-12-31"))
        positions = [html.index(f"Hakutesti {n}") for n in "ABCD"]
        self.assertEqual(positions, sorted(positions))

    def test_start_only_searches_a_single_day(self):
        """Pelkkä alkupäivä hakee yhden päivän."""
        html = page(self.alice.get("/search?start=2099-12-05"))
        self.assertIn("Hakutesti D", html)
        self.assertNotIn("Hakutesti C", html)
        self.assertIn("Tulokset päivälle 5.12.2099", html)

    def test_heading_shows_range(self):
        """Otsikko näyttää aikavälin."""
        html = page(self.alice.get(
            "/search?start=2099-12-02&end=2099-12-03"))
        self.assertIn("Tulokset ajalle 2.12.2099", html)
        self.assertIn("3.12.2099", html)

    def test_end_before_start_shows_error(self):
        """Loppu ennen alkua näyttää virheen."""
        r = self.alice.get("/search?start=2099-12-05&end=2099-12-01")
        self.assertEqual(r.status_code, 200)
        self.assertIn("Loppupäivä ei voi olla ennen alkupäivää", page(r))
        self.assertNotIn("Hakutesti", page(r))

    def test_no_results_message(self):
        """Tyhjä tulos näyttää viestin."""
        html = page(self.alice.get(
            "/search?start=2098-01-01&end=2098-01-31"))
        self.assertIn("Ei ilmoituksia valitulla ajalla", html)

    def test_invalid_dates_are_rejected(self):
        """Virheelliset päivämäärät hylätään."""
        for query in ("start=roskaa", "start=2099-12-01&end=roskaa",
                      "start=2099-13-01"):
            with self.subTest(query=query):
                r = self.alice.get(f"/search?{query}")
                self.assertEqual(r.status_code, 400)

    def test_search_without_dates_shows_only_form(self):
        """Ilman päiviä näytetään vain lomake."""
        html = page(self.alice.get("/search"))
        self.assertIn('name="start"', html)
        self.assertNotIn("Tulokset", html)

    def test_form_is_prefilled(self):
        """Hakulomake on esitäytetty."""
        html = page(self.alice.get(
            "/search?start=2099-12-02&end=2099-12-03"))
        self.assertIn('value="2099-12-02"', html)
        self.assertIn('value="2099-12-03"', html)

    def test_main_page_has_range_form(self):
        """Etusivulla on aikavälihaun lomake."""
        html = page(self.alice.get("/"))
        self.assertIn('name="start"', html)
        self.assertIn('name="end"', html)


def titles(r):
    """Palauttaa sivun ilmoitusten otsikot."""
    return re.findall(r"Peli \d\d", page(r))


class PaginationTests(UserTestCase):
    """Etusivun sivutuksen testit."""
    def setUp(self):
        super().setUp()
        for i in range(1, 26):
            self.alice.post("/new_event", data=event_data(
                title=f"Peli {i:02d}", event_date=f"2099-12-{i:02d}"))

    def test_pages_newest_first(self):
        """Sivut on järjestetty uusimmasta vanhimpaan."""
        p1 = titles(self.alice.get("/"))
        self.assertEqual((p1[0], p1[-1]), ("Peli 25", "Peli 16"))
        p2 = titles(self.alice.get("/?page=2"))
        self.assertEqual((p2[0], p2[-1]), ("Peli 15", "Peli 06"))
        p3 = titles(self.alice.get("/?page=3"))
        self.assertEqual((p3[0], p3[-1]), ("Peli 05", "Peli 01"))

    def test_navigation_links(self):
        """Sivutuksen edellinen- ja seuraava-linkit näkyvät oikein."""
        first = page(self.alice.get("/"))
        self.assertIn("Seuraava", first)
        self.assertNotIn("Edellinen", first)
        last = page(self.alice.get("/?page=3"))
        self.assertIn("Edellinen", last)
        self.assertNotIn("Seuraava", last)

    def test_bad_page_numbers(self):
        """Virheelliset sivunumerot käsitellään siististi."""
        cases = {"abc": "Peli 25", "0": "Peli 25", "-5": "Peli 25",
                 "99": "Peli 05"}
        for value, first in cases.items():
            with self.subTest(page=value):
                r = self.alice.get(f"/?page={value}")
                self.assertEqual(r.status_code, 200)
                self.assertEqual(titles(r)[0], first)

    def test_ordered_by_publish_time_newest_first(self):
        """Järjestys perustuu julkaisuaikaan."""
        db_exec("UPDATE events SET date = '2099-01-01 00:00:00' WHERE id = 1")
        self.assertEqual(titles(self.alice.get("/"))[0], "Peli 01")

    def test_total_count_in_heading(self):
        """Otsikossa näkyy ilmoitusten kokonaismäärä."""
        self.assertIn("Ilmoitukset: 25", page(self.alice.get("/")))


def form_token(c, url):
    """Hakee sivun lomakkeesta CSRF-tunnisteen."""
    html = page(c.get(url))
    return re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)


class CsrfTests(UserTestCase):
    """CSRF-suojauksen testit."""
    def test_post_without_token_rejected(self):
        """POST ilman tunnistetta hylätään."""
        r = self.alice.post("/new_event", data=event_data(), no_csrf=True)
        self.assertEqual(r.status_code, 403)
        self.assertEqual(db_count("events"), 0)

    def test_post_with_wrong_token_rejected(self):
        """POST väärällä tunnisteella hylätään."""
        self.alice.get("/new_event")
        r = self.alice.post("/new_event", data=event_data(csrf_token="wrong"),
                            no_csrf=True)
        self.assertEqual(r.status_code, 403)
        self.assertEqual(db_count("events"), 0)

    def test_post_with_real_token_from_form_accepted(self):
        """Lomakkeen oikea tunniste hyväksytään."""
        token = form_token(self.alice, "/new_event")
        r = self.alice.post("/new_event", no_csrf=True,
                            data=event_data(csrf_token=token))
        self.assertEqual(r.status_code, 302)
        self.assertEqual(db_count("events"), 1)

    def test_other_users_token_does_not_work(self):
        """Toisen käyttäjän tunniste ei kelpaa."""
        token_bob = form_token(self.bob, "/new_event")
        r = self.alice.post("/new_event", no_csrf=True,
                            data=event_data(csrf_token=token_bob))
        self.assertEqual(r.status_code, 403)

    def test_csrf_error_shows_explanation(self):
        """CSRF-virhe näyttää selityksen."""
        r = self.alice.post("/profile", data={"role": "2"}, no_csrf=True)
        self.assertEqual(r.status_code, 403)
        self.assertIn("Lomakkeen tunniste", page(r))

    def test_destructive_actions_need_token(self):
        """Tuhoavat toiminnot vaativat tunnisteen."""
        self.alice.post("/new_event", data=event_data())
        delete = self.alice.post("/delete_event/1", no_csrf=True)
        enroll = self.bob.post("/enroll/1", no_csrf=True)
        logout = self.alice.post("/logout", no_csrf=True)
        self.assertEqual(delete.status_code, 403)
        self.assertEqual(enroll.status_code, 403)
        self.assertEqual(logout.status_code, 403)
        self.assertEqual(self.alice.post("/profile", data={"role": "3"},
                                         no_csrf=True).status_code, 403)
        self.assertEqual(db_count("events"), 1)
        self.assertEqual(db_count("participants"), 0)

    def test_login_and_register_need_token(self):
        """Kirjautuminen ja rekisteröinti vaativat tunnisteen."""
        anon = app_module.app.test_client()
        r = anon.post("/create", no_csrf=True, data={"username": "carol",
                                                     "password1": PASSWORD,
                                                     "password2": PASSWORD,
                                                     "role": "1"})
        self.assertEqual(r.status_code, 403)
        self.assertEqual(db_count("users"), 2)

    def test_every_post_form_contains_token(self):
        """Jokainen POST-lomake sisältää tunnisteen."""
        self.alice.post("/new_event", data=event_data())
        self.bob.post("/enroll/1")
        pages = [
            (app_module.app.test_client(), "/login"),
            (app_module.app.test_client(), "/register"),
            (self.alice, "/"), (self.alice, "/new_event"),
            (self.alice, "/event/1"), (self.bob, "/event/1"),
            (self.alice, "/edit_event/1"), (self.alice, "/profile"),
            (self.alice, "/user/alice"),
        ]
        carol = make_user("carol")
        pages.append((carol, "/event/1"))
        for c, url in pages:
            with self.subTest(url=url):
                html = page(c.get(url))
                post_forms = re.findall(
                    r'<form\b[^>]*method\s*=\s*"post"', html, re.I | re.S)
                self.assertEqual(html.count('name="csrf_token"'),
                                 len(post_forms))

    def test_session_cookie_flags(self):
        """Istuntoevästeen suojausasetukset ovat päällä."""
        cookie = self.client.get("/login").headers.get("Set-Cookie", "")
        self.assertIn("HttpOnly", cookie)
        self.assertIn("SameSite=Lax", cookie)


class XssTests(UserTestCase):
    """XSS-suojauksen testit."""
    PAYLOAD = "<script>alert(1)</script>"

    def test_title_content_and_comment_are_escaped(self):
        """Otsikko, sisältö ja kommentti escapataan."""
        self.alice.post("/new_event", data=event_data(
            title=self.PAYLOAD, content="<img src=x onerror=alert(2)>"))
        self.bob.post("/enroll/1",
                      data={"comment": "<script>alert(3)</script>"})
        urls = ("/", "/event/1", "/search?start=2099-12-01", "/user/alice")
        for url in urls:
            with self.subTest(url=url):
                html = page(self.alice.get(url))
                self.assertNotIn("<script>alert", html)
                self.assertNotIn("<img src=x", html)
        html = page(self.alice.get("/"))
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)

    def test_attribute_breakout_is_escaped_in_edit_form(self):
        """Attribuutista poistuminen estetään muokkauslomakkeessa."""
        self.alice.post("/new_event", data=event_data(
            title='"><img src=x onerror=alert(1)>'))
        html = page(self.alice.get("/edit_event/1"))
        self.assertNotIn('"><img', html)
        self.assertIn("&#34;&gt;&lt;img", html)

    def test_malicious_username_rejected(self):
        """Haitallinen käyttäjätunnus hylätään."""
        register(self.client, "<script>alert(1)</script>")
        self.assertEqual(db_count("users"), 2)

    def test_security_headers(self):
        """Tietoturvaotsikot ovat mukana."""
        r = self.alice.get("/")
        policy = r.headers["Content-Security-Policy"]
        self.assertIn("default-src 'self'", policy)
        self.assertEqual(r.headers["X-Content-Type-Options"], "nosniff")


class SqlInjectionTests(UserTestCase):
    """SQL-injektiosuojauksen testit."""
    def test_login_injection_fails(self):
        """SQL-injektio kirjautumisessa epäonnistuu."""
        anon = app_module.app.test_client()
        for username in ("' OR '1'='1' --", "alice'--", '" OR ""="'):
            with self.subTest(username=username):
                login(anon, username, "' OR '1'='1")
                self.assertEqual(anon.get("/new_event").status_code, 302)

    def test_injection_in_event_fields_stored_literally(self):
        """Injektiomerkkijono tallentuu ilmoituksessa sellaisenaan."""
        evil = "'); DROP TABLE events; --"
        self.alice.post("/new_event",
                        data=event_data(title=evil, content=evil))
        self.assertEqual(db_count("events"), 1)
        self.assertEqual(db_value("SELECT title FROM events"), evil)

    def test_injection_in_comment_and_class_fields(self):
        """Injektio kommentissa ja luokissa ei vaikuta."""
        self.alice.post("/new_event", data=event_data())
        evil = "'); DROP TABLE participants; --"
        self.bob.post("/enroll/1", data={"comment": evil})
        self.assertEqual(db_value("SELECT comment FROM participants"), evil)
        r = self.alice.post("/new_event", data=event_data(
            classes=DEFAULT_CLASSES + [f"Taitotaso:{evil}"]))
        self.assertEqual(r.status_code, 403)

    def test_injection_in_search_and_page_params(self):
        """Injektio haku- ja sivuparametreissa ei vaikuta."""
        r = self.alice.get("/search?start=' OR 1=1 --")
        self.assertEqual(r.status_code, 400)
        r = self.alice.get("/?page=1; DROP TABLE events")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(db_count("users"), 2)

    def test_injection_in_user_page_path(self):
        """Injektio käyttäjäsivun osoitteessa antaa 404."""
        self.assertEqual(self.alice.get("/user/x' OR '1'='1").status_code, 404)


if __name__ == "__main__":
    unittest.main()
