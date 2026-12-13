"""Tietokantayhteyden ja kyselyjen apufunktiot."""
import sqlite3

from flask import g


def get_connection():
    """Avaa tietokantayhteyden."""
    con = sqlite3.connect("database.db")
    con.execute("PRAGMA foreign_keys = ON")
    con.row_factory = sqlite3.Row
    return con


def execute(sql, params=()):
    """Suorittaa muokkaavan kyselyn ja tallentaa viimeisimmän id:n."""
    con = get_connection()

    try:
        result = con.execute(sql, params)
        con.commit()
        g.last_insert_id = result.lastrowid
    finally:
        con.close()


def last_insert_id():
    """Palauttaa viimeksi lisätyn rivin id:n."""
    return g.last_insert_id


def query(sql, params=()):
    """Suorittaa hakukyselyn ja palauttaa rivit."""
    con = get_connection()

    try:
        result = con.execute(sql, params).fetchall()
        return result
    finally:
        con.close()
