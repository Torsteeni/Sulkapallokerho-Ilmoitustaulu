INSERT OR IGNORE INTO users (username, password_hash, role) VALUES ('testi_aino', 'scrypt:32768:8:1$wfEUjWGwQA3wuISY$e2ec5ec5f9c3ded17683c7672fdb1ea1d4652ba535b81885a00d5578a6a21f299de645b939a724e4a0f3cabd0af290c8137d7022dfe13e2388c29694b83a266d', 1);
INSERT OR IGNORE INTO users (username, password_hash, role) VALUES ('testi_eero', 'scrypt:32768:8:1$wfEUjWGwQA3wuISY$e2ec5ec5f9c3ded17683c7672fdb1ea1d4652ba535b81885a00d5578a6a21f299de645b939a724e4a0f3cabd0af290c8137d7022dfe13e2388c29694b83a266d', 2);
INSERT OR IGNORE INTO users (username, password_hash, role) VALUES ('testi_liisa', 'scrypt:32768:8:1$wfEUjWGwQA3wuISY$e2ec5ec5f9c3ded17683c7672fdb1ea1d4652ba535b81885a00d5578a6a21f299de645b939a724e4a0f3cabd0af290c8137d7022dfe13e2388c29694b83a266d', 3);
INSERT OR IGNORE INTO users (username, password_hash, role) VALUES ('testi_mikko', 'scrypt:32768:8:1$wfEUjWGwQA3wuISY$e2ec5ec5f9c3ded17683c7672fdb1ea1d4652ba535b81885a00d5578a6a21f299de645b939a724e4a0f3cabd0af290c8137d7022dfe13e2388c29694b83a266d', 1);
INSERT OR IGNORE INTO users (username, password_hash, role) VALUES ('testi_sanna', 'scrypt:32768:8:1$wfEUjWGwQA3wuISY$e2ec5ec5f9c3ded17683c7672fdb1ea1d4652ba535b81885a00d5578a6a21f299de645b939a724e4a0f3cabd0af290c8137d7022dfe13e2388c29694b83a266d', 2);
INSERT OR IGNORE INTO users (username, password_hash, role) VALUES ('testi_jussi', 'scrypt:32768:8:1$wfEUjWGwQA3wuISY$e2ec5ec5f9c3ded17683c7672fdb1ea1d4652ba535b81885a00d5578a6a21f299de645b939a724e4a0f3cabd0af290c8137d7022dfe13e2388c29694b83a266d', 3);

INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Rento peli aloittelijoille. Mailoja voi lainata.', '2026-11-01 10:00:00', (SELECT id FROM users WHERE username = 'testi_aino'),
       '[TESTI] Aloittelijoiden ilta', 1, '2026-11-10', '18:00', 8
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Aloittelijoiden ilta');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Tunnin vuoro ennen työpäivää.', '2026-11-02 10:00:00', (SELECT id FROM users WHERE username = 'testi_eero'),
       '[TESTI] Aamupeli ennen töitä', 3, '2026-11-15', '07:00', 4
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Aamupeli ennen töitä');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Vapaamuotoista nelinpeliä, kaikki tasot tervetulleita.', '2026-11-03 10:00:00', (SELECT id FROM users WHERE username = 'testi_liisa'),
       '[TESTI] Sunnuntaipelit', 2, '2026-11-22', '16:00', 6
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Sunnuntaipelit');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Etsitään pelikaveria kaksinpeliin.', '2026-11-04 10:00:00', (SELECT id FROM users WHERE username = 'testi_mikko'),
       '[TESTI] Kaksinpelin harjoitukset', 1, '2026-11-26', '19:00', 2
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Kaksinpelin harjoitukset');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Perjantain rento pelivuoro. Omat mailat mukaan.', '2026-11-05 10:00:00', (SELECT id FROM users WHERE username = 'testi_sanna'),
       '[TESTI] Perjantaipelit Kumpulassa', 1, '2026-12-04', '17:00', 8
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Perjantaipelit Kumpulassa');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Tämä tapahtuma on täynnä, hyvä testata täyttä tilaa.', '2026-11-06 10:00:00', (SELECT id FROM users WHERE username = 'testi_jussi'),
       '[TESTI] Täysi nelinpeli', 2, '2026-12-05', '18:30', 3
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Täysi nelinpeli');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Kovatahtinen harjoitus edistyneille pelaajille.', '2026-11-07 10:00:00', (SELECT id FROM users WHERE username = 'testi_liisa'),
       '[TESTI] Edistyneiden treenit', 3, '2026-12-06', '20:00', 6
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Edistyneiden treenit');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Harjoitellaan tulevaa kevätturnausta varten.', '2026-11-08 10:00:00', (SELECT id FROM users WHERE username = 'testi_eero'),
       '[TESTI] Keskitason turnausharjoitus', 2, '2026-12-08', '18:00', 8
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Keskitason turnausharjoitus');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Nopea tunti lounastauolla.', '2026-11-09 10:00:00', (SELECT id FROM users WHERE username = 'testi_sanna'),
       '[TESTI] Lounaspeli keskustassa', 3, '2026-12-09', '12:00', 4
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Lounaspeli keskustassa');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Opastus perusiskuihin ja sääntöihin.', '2026-11-10 10:00:00', (SELECT id FROM users WHERE username = 'testi_aino'),
       '[TESTI] Aloittelijan ensimmäinen kerta', 1, '2026-12-10', '17:30', 10
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Aloittelijan ensimmäinen kerta');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Sekapari-illan kunniaksi nelinpeliä.', '2026-11-11 10:00:00', (SELECT id FROM users WHERE username = 'testi_mikko'),
       '[TESTI] Torstain nelinpeli', 1, '2026-12-11', '19:00', 4
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Torstain nelinpeli');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Rento pelailta opiskelijoille ja muille.', '2026-11-12 10:00:00', (SELECT id FROM users WHERE username = 'testi_jussi'),
       '[TESTI] Otaniemen iltavuoro', 2, '2026-12-12', '20:30', 6
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Otaniemen iltavuoro');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Pienimuotoinen turnaus. Mukaan mahtuu kahdeksan pelaajaa. Ilmoittaudu ajoissa!', '2026-11-13 10:00:00', (SELECT id FROM users WHERE username = 'testi_liisa'),
       '[TESTI] Viikonlopputurnaus', 1, '2026-12-13', '10:00', 8
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Viikonlopputurnaus');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Joulukuun viimeiset aamuvuorot.', '2026-11-14 10:00:00', (SELECT id FROM users WHERE username = 'testi_eero'),
       '[TESTI] Aamupelit ennen joulua', 3, '2026-12-15', '07:30', 4
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Aamupelit ennen joulua');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Rento pikkujoulupeli, glögit pelin jälkeen.', '2026-11-15 10:00:00', (SELECT id FROM users WHERE username = 'testi_sanna'),
       '[TESTI] Pikkujoulupeli', 2, '2026-12-17', '18:00', 12
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Pikkujoulupeli');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Tekniikkaharjoituksia: lyönnit ja jalkatyö.', '2026-11-16 10:00:00', (SELECT id FROM users WHERE username = 'testi_aino'),
       '[TESTI] Tiistain treenit', 1, '2026-12-22', '18:00', 6
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Tiistain treenit');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Joulun jälkeinen liikuntahetki.', '2026-11-17 10:00:00', (SELECT id FROM users WHERE username = 'testi_mikko'),
       '[TESTI] Tapaninpäivän peli', 3, '2026-12-26', '14:00', 4
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Tapaninpäivän peli');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Päätetään vuosi pelaamalla.', '2026-11-18 10:00:00', (SELECT id FROM users WHERE username = 'testi_jussi'),
       '[TESTI] Vuoden viimeinen peli', 1, '2026-12-30', '17:00', 8
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Vuoden viimeinen peli');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Nollataan aivot uuden vuoden alkuun.', '2026-11-19 10:00:00', (SELECT id FROM users WHERE username = 'testi_liisa'),
       '[TESTI] Uudenvuodenpäivän ilmapeli', 2, '2027-01-01', '15:00', 6
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Uudenvuodenpäivän ilmapeli');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Uuden vuoden lupausten ensimmäinen peli.', '2026-11-20 10:00:00', (SELECT id FROM users WHERE username = 'testi_eero'),
       '[TESTI] Tammikuun aloitus', 1, '2027-01-05', '18:00', 8
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Tammikuun aloitus');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Nelinpeliä keskitason pelaajille.', '2026-11-21 10:00:00', (SELECT id FROM users WHERE username = 'testi_sanna'),
       '[TESTI] Keskitason nelinpeli', 3, '2027-01-08', '19:00', 4
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Keskitason nelinpeli');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Viikon aloitus rauhallisesti ja pelin iloa korostaen.', '2026-11-22 10:00:00', (SELECT id FROM users WHERE username = 'testi_aino'),
       '[TESTI] Aloittelijoiden kurssiviikko', 2, '2027-01-12', '17:00', 10
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Aloittelijoiden kurssiviikko');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Kaksinpelejä korkealla tasolla.', '2026-11-23 10:00:00', (SELECT id FROM users WHERE username = 'testi_mikko'),
       '[TESTI] Edistyneiden kaksinpelit', 1, '2027-01-15', '20:00', 2
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Edistyneiden kaksinpelit');
INSERT INTO events (content, date, user_id, title, location, event_date, event_time, max_players)
SELECT 'Viikonlopun aloitus pelaten.', '2026-11-24 10:00:00', (SELECT id FROM users WHERE username = 'testi_jussi'),
       '[TESTI] Perjantain pelailu', 3, '2027-01-22', '18:00', 6
WHERE NOT EXISTS (SELECT 1 FROM events WHERE title = '[TESTI] Perjantain pelailu');

-- ---------- ILMOITTAUTUMISET ----------
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Aamupeli ennen töitä' AND u.username = 'testi_liisa';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Sunnuntaipelit' AND u.username = 'testi_mikko';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Sunnuntaipelit' AND u.username = 'testi_sanna';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Kaksinpelin harjoitukset' AND u.username = 'testi_sanna';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Perjantaipelit Kumpulassa' AND u.username = 'testi_jussi';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Perjantaipelit Kumpulassa' AND u.username = 'testi_aino';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Perjantaipelit Kumpulassa' AND u.username = 'testi_eero';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Perjantaipelit Kumpulassa' AND u.username = 'testi_liisa';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Täysi nelinpeli' AND u.username = 'testi_aino';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Täysi nelinpeli' AND u.username = 'testi_eero';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Edistyneiden treenit' AND u.username = 'testi_eero';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Keskitason turnausharjoitus' AND u.username = 'testi_mikko';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Keskitason turnausharjoitus' AND u.username = 'testi_sanna';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Lounaspeli keskustassa' AND u.username = 'testi_mikko';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Lounaspeli keskustassa' AND u.username = 'testi_jussi';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Lounaspeli keskustassa' AND u.username = 'testi_aino';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Otaniemen iltavuoro' AND u.username = 'testi_eero';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Viikonlopputurnaus' AND u.username = 'testi_mikko';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Viikonlopputurnaus' AND u.username = 'testi_sanna';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Aamupelit ennen joulua' AND u.username = 'testi_sanna';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Aamupelit ennen joulua' AND u.username = 'testi_jussi';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Aamupelit ennen joulua' AND u.username = 'testi_aino';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Pikkujoulupeli' AND u.username = 'testi_jussi';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Pikkujoulupeli' AND u.username = 'testi_aino';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Pikkujoulupeli' AND u.username = 'testi_eero';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Pikkujoulupeli' AND u.username = 'testi_liisa';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Tapaninpäivän peli' AND u.username = 'testi_eero';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Vuoden viimeinen peli' AND u.username = 'testi_liisa';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Vuoden viimeinen peli' AND u.username = 'testi_mikko';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Uudenvuodenpäivän ilmapeli' AND u.username = 'testi_sanna';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Uudenvuodenpäivän ilmapeli' AND u.username = 'testi_jussi';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Uudenvuodenpäivän ilmapeli' AND u.username = 'testi_aino';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Tammikuun aloitus' AND u.username = 'testi_jussi';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Tammikuun aloitus' AND u.username = 'testi_aino';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Tammikuun aloitus' AND u.username = 'testi_liisa';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Tammikuun aloitus' AND u.username = 'testi_mikko';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Aloittelijoiden kurssiviikko' AND u.username = 'testi_liisa';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Edistyneiden kaksinpelit' AND u.username = 'testi_liisa';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Perjantain pelailu' AND u.username = 'testi_mikko';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Perjantain pelailu' AND u.username = 'testi_sanna';
INSERT OR IGNORE INTO participants (event_id, user_id)
SELECT e.id, u.id FROM events e, users u WHERE e.title = '[TESTI] Perjantain pelailu' AND u.username = 'testi_aino';

WITH test_classes (event_title, title, value) AS (
    VALUES
        ('[TESTI] Aloittelijoiden ilta', 'Taitotaso', 'Aloittelija'),
        ('[TESTI] Aloittelijoiden ilta', 'Pelimuoto', 'Harjoitukset'),

        ('[TESTI] Aamupeli ennen töitä', 'Taitotaso', 'Keskitaso'),
        ('[TESTI] Aamupeli ennen töitä', 'Pelimuoto', 'Kaksinpeli'),

        ('[TESTI] Sunnuntaipelit', 'Taitotaso', 'Keskitaso'),
        ('[TESTI] Sunnuntaipelit', 'Pelimuoto', 'Nelinpeli'),

        ('[TESTI] Kaksinpelin harjoitukset', 'Taitotaso', 'Aloittelija'),
        ('[TESTI] Kaksinpelin harjoitukset', 'Pelimuoto', 'Kaksinpeli'),

        ('[TESTI] Perjantaipelit Kumpulassa', 'Taitotaso', 'Keskitaso'),
        ('[TESTI] Perjantaipelit Kumpulassa', 'Pelimuoto', 'Nelinpeli'),

        ('[TESTI] Täysi nelinpeli', 'Taitotaso', 'Edistynyt'),
        ('[TESTI] Täysi nelinpeli', 'Pelimuoto', 'Nelinpeli'),

        ('[TESTI] Edistyneiden treenit', 'Taitotaso', 'Edistynyt'),
        ('[TESTI] Edistyneiden treenit', 'Pelimuoto', 'Harjoitukset'),

        ('[TESTI] Keskitason turnausharjoitus', 'Taitotaso', 'Keskitaso'),
        ('[TESTI] Keskitason turnausharjoitus', 'Pelimuoto', 'Turnaus'),

        ('[TESTI] Lounaspeli keskustassa', 'Taitotaso', 'Keskitaso'),
        ('[TESTI] Lounaspeli keskustassa', 'Pelimuoto', 'Kaksinpeli'),

        ('[TESTI] Aloittelijan ensimmäinen kerta', 'Taitotaso', 'Aloittelija'),
        ('[TESTI] Aloittelijan ensimmäinen kerta', 'Pelimuoto', 'Harjoitukset'),

        ('[TESTI] Torstain nelinpeli', 'Taitotaso', 'Keskitaso'),
        ('[TESTI] Torstain nelinpeli', 'Pelimuoto', 'Sekanelinpeli'),

        ('[TESTI] Otaniemen iltavuoro', 'Taitotaso', 'Keskitaso'),
        ('[TESTI] Otaniemen iltavuoro', 'Pelimuoto', 'Nelinpeli'),

        ('[TESTI] Viikonlopputurnaus', 'Taitotaso', 'Edistynyt'),
        ('[TESTI] Viikonlopputurnaus', 'Pelimuoto', 'Turnaus'),

        ('[TESTI] Aamupelit ennen joulua', 'Taitotaso', 'Keskitaso'),
        ('[TESTI] Aamupelit ennen joulua', 'Pelimuoto', 'Kaksinpeli'),

        ('[TESTI] Pikkujoulupeli', 'Taitotaso', 'Keskitaso'),
        ('[TESTI] Pikkujoulupeli', 'Pelimuoto', 'Nelinpeli'),

        ('[TESTI] Tiistain treenit', 'Taitotaso', 'Keskitaso'),
        ('[TESTI] Tiistain treenit', 'Pelimuoto', 'Harjoitukset'),

        ('[TESTI] Tapaninpäivän peli', 'Taitotaso', 'Keskitaso'),
        ('[TESTI] Tapaninpäivän peli', 'Pelimuoto', 'Kaksinpeli'),

        ('[TESTI] Vuoden viimeinen peli', 'Taitotaso', 'Keskitaso'),
        ('[TESTI] Vuoden viimeinen peli', 'Pelimuoto', 'Nelinpeli'),

        ('[TESTI] Uudenvuodenpäivän ilmapeli', 'Taitotaso', 'Keskitaso'),
        ('[TESTI] Uudenvuodenpäivän ilmapeli', 'Pelimuoto', 'Kaksinpeli'),

        ('[TESTI] Tammikuun aloitus', 'Taitotaso', 'Aloittelija'),
        ('[TESTI] Tammikuun aloitus', 'Pelimuoto', 'Harjoitukset'),

        ('[TESTI] Keskitason nelinpeli', 'Taitotaso', 'Keskitaso'),
        ('[TESTI] Keskitason nelinpeli', 'Pelimuoto', 'Nelinpeli'),

        ('[TESTI] Aloittelijoiden kurssiviikko', 'Taitotaso', 'Aloittelija'),
        ('[TESTI] Aloittelijoiden kurssiviikko', 'Pelimuoto', 'Harjoitukset'),

        ('[TESTI] Edistyneiden kaksinpelit', 'Taitotaso', 'Edistynyt'),
        ('[TESTI] Edistyneiden kaksinpelit', 'Pelimuoto', 'Kaksinpeli'),

        ('[TESTI] Perjantain pelailu', 'Taitotaso', 'Keskitaso'),
        ('[TESTI] Perjantain pelailu', 'Pelimuoto', 'Nelinpeli')
)
INSERT OR IGNORE INTO event_classes (event_id, title, value)
SELECT e.id, tc.title, tc.value
FROM test_classes tc
JOIN events e ON e.title = tc.event_title
JOIN classes c ON c.title = tc.title AND c.value = tc.value;