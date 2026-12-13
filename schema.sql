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

CREATE TABLE classes (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    value TEXT NOT NULL,
    UNIQUE (title, value)
);

CREATE TABLE event_classes (
    id INTEGER PRIMARY KEY,
    event_id INTEGER NOT NULL REFERENCES events ON DELETE CASCADE,
    title TEXT NOT NULL,
    value TEXT NOT NULL,
    UNIQUE (event_id, title, value)
);

CREATE TABLE participants (
    id INTEGER PRIMARY KEY,
    event_id INTEGER REFERENCES events,
    user_id INTEGER REFERENCES users,
    comment TEXT,
    UNIQUE (user_id, event_id)
);

INSERT INTO roles (status) VALUES
    ('Aloittelija pelaaja'),
    ('Keskitason pelaaja'),
    ('Edistynyt pelaaja');

INSERT INTO locations (place) VALUES
    ('Kumpula Unisport'),
    ('Otaniemi Unisport'),
    ('Keskusta Unisport');

INSERT INTO classes (title, value) VALUES
    ('Taitotaso', 'Aloittelija'),
    ('Taitotaso', 'Keskitaso'),
    ('Taitotaso', 'Edistynyt'),
    ('Pelimuoto', 'Kaksinpeli'),
    ('Pelimuoto', 'Nelinpeli'),
    ('Pelimuoto', 'Sekanelinpeli'),
    ('Pelimuoto', 'Harjoitukset'),
    ('Pelimuoto', 'Turnaus');

