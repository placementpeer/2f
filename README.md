# Classroom Project: SQL Injection — Attack & Defense

A hands-on demo you run entirely on your own laptop (no internet, no real
target, no other machines involved). Students watch a login form get
broken with a one-line trick, then watch the exact same trick fail once
the code is fixed properly.

**Concept covered:** SQL Injection — #1 most classic entry in the
OWASP Top 10 web vulnerabilities. Directly relevant to any "intro to
cybersecurity" or "secure coding" syllabus.

---

## What's in this folder

| File                  | Purpose                                              |
|-----------------------|-------------------------------------------------------|
| `init_db.py`          | Creates `users.db`, a tiny SQLite table of sample users |
| `vulnerable_app.py`   | A login page with a classic SQL injection bug         |
| `secure_app.py`       | The same login page, fixed with parameterized queries |
| `templates/login.html`| Shared login page (shows the exact SQL query live)    |
| `templates/welcome.html` | Shown after a "successful" login, with the DB rows returned |

## One-time setup (5 minutes before class)

```bash
pip install flask
python3 init_db.py
```

This creates `users.db` with 4 fake accounts (admin, alice, bob, carol —
all obviously fake demo credentials, never reuse real ones).

## Running the demo in class

### Step 1 — Show the attack

```bash
python3 vulnerable_app.py
```

Open **http://127.0.0.1:5000** in a browser, projected on screen.

1. First try logging in normally with a wrong password → fails, as expected.
2. Then try the payload, in the **Username** field:

   ```
   admin' --
   ```
   Password: anything (e.g. `x`)

   → **You're logged in as admin, without knowing the password.**

   The page also displays the raw SQL query that ran, e.g.:
   ```sql
   SELECT id, username, password, role FROM users
   WHERE username = 'admin' --' AND password = 'x'
   ```
   Point out to students: `--` starts a SQL comment, so everything after
   it (including the password check) is deleted from the query before it
   even runs. The database was never "hacked" — it just faithfully ran
   the exact instructions it was given, which the attacker rewrote.

3. For a bigger "wow" moment, dump **every** user in the table:

   ```
   Username: ' OR '1'='1
   Password: ' OR '1'='1
   ```
   This makes the WHERE clause always true, returning all rows — a
   real-world version of how attackers exfiltrate entire user tables.

Stop the app with `Ctrl+C` when done.

### Step 2 — Show the fix

```bash
python3 secure_app.py
```

Open **http://127.0.0.1:5001** and try the *exact same payloads*:

- `admin' --` → now just "Invalid username or password."
- `' OR '1'='1` → also fails.

Show students the one-line diff that mattered:

```python
# VULNERABLE — input pasted directly into the SQL text
query = f"SELECT ... WHERE username = '{username}' AND password = '{password}'"
cur.execute(query)

# SECURE — input passed separately as parameters (placeholders)
query = "SELECT ... WHERE username = ? AND password = ?"
cur.execute(query, (username, password))
```

The database driver keeps *code* (the query structure) and *data* (what
the user typed) in two separate channels, so user input can never change
what the query means — no matter what characters it contains.

---

## Suggested class flow (~30-40 min)

1. **Concept intro (5 min):** What is SQL injection, why does it happen,
   real-world impact (mention it's been behind breaches at large
   companies over the years — a good prompt for students to research
   one recent case themselves).
2. **Live attack (10 min):** Steps above on `vulnerable_app.py`.
3. **Live fix (10 min):** Steps above on `secure_app.py`, comparing code.
4. **Discussion / Q&A (10-15 min):** see prompts below.

## Discussion questions for students

- Why does the database "trust" the query text instead of checking if
  it looks suspicious?
- Besides login forms, where else could user input reach a database
  query (search boxes, URL parameters, API requests)?
- What other input-handling bugs follow the same *"data got treated as
  code"* pattern? (XSS, command injection are good follow-up topics.)
- Why is "we'll just filter out quotes" a weak defense compared to
  parameterized queries?

## Optional extensions (if time allows / for advanced students)

- Add a second vulnerable field (e.g. a "search users" box) and have
  students find the payload themselves.
- Show `sqlite3`'s `?` placeholders vs. other DB libraries' equivalents
  (`%s` in psycopg2, named parameters in SQLAlchemy) so students see the
  pattern generalizes across languages/frameworks.
- Briefly mention ORMs (SQLAlchemy, Django ORM) as a way many production
  apps avoid writing raw SQL at all.

---

## Ethical/legal note (worth stating explicitly in class)

Everything here runs **only on your laptop, against a database you
created**. Make it clear to students that trying these techniques
against any website, app, or system they don't own or have explicit
written permission to test is illegal in most jurisdictions (unauthorized
access laws) — the value of this exercise is understanding *how the
vulnerability works and how to prevent it*, not attacking real targets.
