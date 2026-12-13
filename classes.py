"""Ilmoitusten luokittelujen haku tietokannasta."""
import db


def get_all_classes():
    """Palauttaa kaikki luokittelut sanakirjana: otsikko -> arvot."""
    rows = db.query("SELECT title, value FROM classes ORDER BY id")
    all_classes = {}
    for row in rows:
        all_classes.setdefault(row["title"], []).append(row["value"])
    return all_classes
