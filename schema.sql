CREATE TABLE roles (
    id INTEGER PRIMARY KEY,
    status TEXT UNIQUE
);

CREATE TABLE locations (
    id INTEGER PRIMARY KEY,
    place TEXT UNIQUE
);

CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE,
    password_hash TEXT,
    role INTEGER REFERENCES roles
);

CREATE TABLE events (
    id INTEGER PRIMARY KEY,
    content TEXT,
    date TEXT,
    user_id INTEGER REFERENCES users,
    title TEXT,
    location INTEGER REFERENCES locations,
    event_date TEXT,
    event_time TEXT,
    max_players INTEGER
);

CREATE TABLE participants (
    id INTEGER PRIMARY KEY,
    event_id INTEGER REFERENCES events,
    user_id INTEGER REFERENCES users,
    UNIQUE (user_id, event_id)
);

CREATE TABLE visits (
    id INTEGER PRIMARY KEY,
    visited_at TEXT
);

INSERT INTO roles (status) VALUES
    ('Aloittelija pelaaja'),
    ('Keskitason pelaaja'),
    ('Edistynyt pelaaja');

INSERT INTO locations (place) VALUES
    ('Kumpula Unisport'),
    ('Otaniemi Unisport'),
    ('Keskusta Unisport');