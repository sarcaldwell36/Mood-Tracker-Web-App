from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session


app = Flask(__name__)
DB_NAME = "mood.db"

app = Flask(__name__)
app.secret_key = "supersecretrandomkey"  # Change this to anything random


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS moods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mood TEXT NOT NULL,
            energy INTEGER NOT NULL,
            note TEXT,
            date TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        mood = request.form["mood"]
        energy = request.form["energy"]
        note = request.form["note"]
        date = datetime.now().strftime("%Y-%m-%d")

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO moods (mood, energy, note, date) VALUES (?, ?, ?, ?)",
            (mood, energy, note, date)
        )
        conn.commit()
        conn.close()

        return redirect(url_for("history"))

    return render_template("index.html")

# Hardcoded password
PASSWORD = "enterpasswordhere"  # Change this to whatever you like

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        entered = request.form["password"]
        if entered == PASSWORD:
            session["logged_in"] = True
            return redirect(url_for("history"))
        else:
            error = "Incorrect password. Try again."
            return render_template("login.html", error=error)
    return render_template("login.html", error=None)

@app.route("/history")
def history():
    if not session.get("logged_in"):
        return redirect(url_for("login"))

    conn = get_db_connection()
    entries = conn.execute("SELECT * FROM moods ORDER BY date DESC").fetchall()
    conn.close()
    return render_template("history.html", entries=entries)



if __name__ == "__main__":
    init_db()
    app.run(debug=True)
