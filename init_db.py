"""
init_db.py
Creates a sample SQLite database (users.db) with a users table
so we have something realistic to attack/protect in the demo.

Run this once before starting either app:
    python3 init_db.py
"""

import sqlite3
import os

DB_FILE = "users.db"

# Start fresh every time so the demo is repeatable in class
if os.path.exists(DB_FILE):
    os.remove(DB_FILE)

conn = sqlite3.connect(DB_FILE)
cur = conn.cursor()

cur.execute("""
    CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL
    )
""")

# Sample accounts - obviously these are fake demo credentials only
sample_users = [
    ("admin", "SuperSecret123", "admin"),
    ("alice", "alicepass", "student"),
    ("bob", "bobpassword", "student"),
    ("carol", "carol@2024", "student"),
]

cur.executemany(
    "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
    sample_users
)

conn.commit()
conn.close()

print(f"Created {DB_FILE} with {len(sample_users)} sample users.")
print("Table: users(id, username, password, role)")
