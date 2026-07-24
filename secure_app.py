"""
secure_app.py
-------------
The FIXED version of the same login form.

The only real change: user input is passed as a *parameter* to the
database driver instead of being pasted into the SQL string. The
database engine keeps code and data strictly separate, so an attacker's
input is always treated as a literal value - it can never change the
structure of the query.

Run:
    python3 secure_app.py
Then open http://127.0.0.1:5001 in a browser and try the SAME payloads
that worked against vulnerable_app.py:

    Username: admin' --
    Username: ' OR '1'='1

They will now just fail to log in, exactly like any other wrong input.
"""

from flask import Flask, request, render_template
import sqlite3

app = Flask(__name__)

def get_connection():
    return sqlite3.connect("users.db")

@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    query_shown = None
    last_username = ""
    last_password = ""

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        last_username, last_password = username, password

        # SAFE LINE: placeholders (?) + a separate tuple of values.
        # The input is never concatenated into the SQL text.
        query = "SELECT id, username, password, role FROM users WHERE username = ? AND password = ?"
        query_shown = f"{query}   -- params: ({username!r}, {password!r})"

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(query, (username, password))   # <-- safe parameter binding
            rows = cur.fetchall()
        except sqlite3.Error as e:
            rows = []
            error = f"Database error: {e}"
        conn.close()

        if rows:
            return render_template("welcome.html", rows=rows)
        elif not error:
            error = "Invalid username or password."

    return render_template(
        "login.html",
        app_title="Student Portal Login",
        mode="secure",
        error=error,
        query_shown=query_shown,
        last_username=last_username,
        last_password=last_password,
    )

if __name__ == "__main__":
    app.run(debug=True, port=5001)
