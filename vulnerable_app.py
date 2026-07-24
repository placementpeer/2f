"""
vulnerable_app.py
-----------------
INTENTIONALLY INSECURE login form for classroom demonstration only.

It builds a SQL query by directly pasting user input into a string,
which lets an attacker change the *meaning* of the query instead of
just supplying a value. This is the classic SQL Injection vulnerability
(OWASP Top 10 - Injection).

Run:
    python3 vulnerable_app.py
Then open http://127.0.0.1:5000 in a browser.

Try logging in with:
    Username: admin
    Password: WRONG_PASSWORD                -> fails, as expected

Then try the injection payload:
    Username: admin' --
    Password: (anything)
    -> logs in as admin WITHOUT knowing the password!

Or, to dump every user in the table:
    Username: ' OR '1'='1
    Password: ' OR '1'='1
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

        # !!! VULNERABLE LINE !!!
        # User input is pasted directly into the SQL string.
        query = (
            f"SELECT id, username, password, role FROM users "
            f"WHERE username = '{username}' AND password = '{password}'"
        )
        query_shown = query  # shown on screen so students see exactly what runs

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(query)          # <-- executes whatever the attacker crafted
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
        mode="vulnerable",
        error=error,
        query_shown=query_shown,
        last_username=last_username,
        last_password=last_password,
    )

if __name__ == "__main__":
    app.run(debug=True, port=5000)
