from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import sqlite3
from pathlib import Path
from datetime import date, datetime, timedelta

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "journey.db"

MOTIVATIONS = [
    "Small steps every day lead to big achievements.",
    "Discipline today = Success tomorrow.",
    "You don't need to feel motivated. You need to start.",
    "One focused hour is better than three distracted hours.",
    "Your future rank is built by today's effort.",
    "Progress, not perfection. Show up again today."
]

def get_db():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS updates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                study_date TEXT NOT NULL,
                subject TEXT NOT NULL,
                topics TEXT NOT NULL,
                study_hours REAL NOT NULL DEFAULT 0,
                pyqs INTEGER NOT NULL DEFAULT 0,
                correct INTEGER NOT NULL DEFAULT 0,
                takeaway TEXT DEFAULT '',
                difficulties TEXT DEFAULT '',
                created_at TEXT NOT NULL
            )
        """)

@app.route("/")
def dashboard():
    init_db()
    with get_db() as conn:
        updates = conn.execute(
            "SELECT * FROM updates ORDER BY study_date DESC, id DESC LIMIT 5"
        ).fetchall()
        totals = conn.execute("""
            SELECT COALESCE(SUM(study_hours),0) AS hours,
                   COALESCE(SUM(pyqs),0) AS pyqs,
                   COALESCE(SUM(correct),0) AS correct,
                   COUNT(DISTINCT study_date) AS active_days
            FROM updates
        """).fetchone()
        subject_rows = conn.execute("""
            SELECT subject, COALESCE(SUM(study_hours),0) AS hours,
                   COALESCE(SUM(pyqs),0) AS pyqs
            FROM updates GROUP BY subject ORDER BY hours DESC
        """).fetchall()
        recent_dates = conn.execute(
            "SELECT DISTINCT study_date FROM updates ORDER BY study_date DESC LIMIT 60"
        ).fetchall()

    # Current streak counts consecutive calendar days ending today or yesterday.
    active = {row["study_date"] for row in recent_dates}
    streak = 0
    cursor = date.today()
    if cursor.isoformat() not in active:
        cursor -= timedelta(days=1)
    while cursor.isoformat() in active:
        streak += 1
        cursor -= timedelta(days=1)

    motivation = MOTIVATIONS[date.today().toordinal() % len(MOTIVATIONS)]
    accuracy = round((totals["correct"] / totals["pyqs"]) * 100) if totals["pyqs"] else 0
    return render_template(
        "dashboard.html",
        updates=updates, totals=totals, subjects=subject_rows,
        streak=streak, motivation=motivation, accuracy=accuracy,
        today=date.today().isoformat()
    )

@app.route("/add-update", methods=["POST"])
def add_update():
    init_db()
    study_date = request.form.get("study_date", date.today().isoformat())
    subject = request.form.get("subject", "").strip()
    topics = request.form.get("topics", "").strip()
    takeaway = request.form.get("takeaway", "").strip()
    difficulties = request.form.get("difficulties", "").strip()
    try:
        hours = float(request.form.get("study_hours", 0))
        pyqs = int(request.form.get("pyqs", 0))
        correct = int(request.form.get("correct", 0))
        if hours < 0 or pyqs < 0 or correct < 0 or correct > pyqs:
            raise ValueError
    except ValueError:
        flash("Please enter valid numbers. Correct answers cannot exceed PYQs.", "error")
        return redirect(url_for("dashboard"))

    if not subject or not topics:
        flash("Please enter a subject and the topics you studied.", "error")
        return redirect(url_for("dashboard"))

    with get_db() as conn:
        conn.execute("""
            INSERT INTO updates
            (study_date, subject, topics, study_hours, pyqs, correct, takeaway, difficulties, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (study_date, subject, topics, hours, pyqs, correct, takeaway,
              difficulties, datetime.now().isoformat(timespec="seconds")))
    flash("Update saved. Keep showing up, Ayush!", "success")
    return redirect(url_for("dashboard"))

@app.route("/updates")
def all_updates():
    init_db()
    with get_db() as conn:
        updates = conn.execute(
            "SELECT * FROM updates ORDER BY study_date DESC, id DESC"
        ).fetchall()
    return render_template("updates.html", updates=updates)

@app.route("/delete-update/<int:update_id>", methods=["POST"])
def delete_update(update_id):
    with get_db() as conn:
        conn.execute("DELETE FROM updates WHERE id = ?", (update_id,))
    flash("Update deleted.", "success")
    return redirect(url_for("all_updates"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
