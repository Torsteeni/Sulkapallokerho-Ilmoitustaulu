import random
import sqlite3

db = sqlite3.connect("database.db")

db.execute("DELETE FROM participants")
db.execute("DELETE FROM event_classes")
db.execute("DELETE FROM events")
db.execute("DELETE FROM users")

user_count = 1000
event_count = 10**5
participant_count = 10**6

for i in range(1, user_count + 1):
    db.execute("INSERT INTO users (username, role) VALUES (?, ?)",
               ["user" + str(i), random.randint(1, 3)])

for i in range(1, event_count + 1):
    user_id = random.randint(1, user_count)
    location = random.randint(1, 3)
    event_date = "2026-%02d-%02d" % (random.randint(1, 12),
                                     random.randint(1, 28))
    db.execute("""INSERT INTO events (content, date, user_id, title,
                                      location, event_date, event_time,
                                      max_players)
                  VALUES (?, datetime('now', 'localtime'), ?, ?, ?, ?,
                          '18:00', 10)""",
               ["sisältö" + str(i), user_id, "tapahtuma" + str(i),
                location, event_date])
    db.execute("""INSERT INTO event_classes (event_id, title, value)
                  VALUES (?, 'Taitotaso', 'Aloittelija')""", [i])

for i in range(1, participant_count + 1):
    user_id = random.randint(1, user_count)
    event_id = random.randint(1, event_count)
    db.execute("""INSERT OR IGNORE INTO participants (user_id, event_id)
                  VALUES (?, ?)""", [user_id, event_id])

db.commit()
db.close()