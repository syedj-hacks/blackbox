"""BlackBox Range — Scoreboard service.

A tiny standalone Flask app to track CTF flag captures for the BlackBox lab.
Flags are submitted as plaintext; only their SHA-256 hashes live in flags.json,
so that file can be committed without spoiling the CTF.

Progress is stored in a file-based sqlite DB on a mounted Docker volume so it
survives `docker compose down` (without -v). The Reset button (guarded by a
typed confirmation) clears it back to empty.
"""

import hashlib
import json
import os
import sqlite3
from datetime import datetime, timezone

from flask import (
    Flask,
    flash,
    g,
    redirect,
    render_template,
    request,
    url_for,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FLAGS_FILE = os.environ.get("FLAGS_FILE", os.path.join(BASE_DIR, "flags.json"))
# Default lives on the mounted volume (see docker-compose). Falls back to a
# local file for bare `python app.py` development.
DB_PATH = os.environ.get("SCOREBOARD_DB", os.path.join(BASE_DIR, "data", "scoreboard.db"))

app = Flask(__name__)
# Only used to sign flash-message cookies; this is a solo, localhost-only lab.
app.secret_key = os.environ.get("SECRET_KEY", "blackbox-scoreboard-local-only")


def load_flags():
    """Return the ordered list of flag definitions from flags.json."""
    with open(FLAGS_FILE, "r", encoding="utf-8") as fh:
        return json.load(fh)["flags"]


FLAGS = load_flags()


def get_db():
    if "db" not in g:
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS solves (
            flag_id   TEXT PRIMARY KEY,
            solved_at TEXT NOT NULL
        )
        """
    )
    db.commit()


with app.app_context():
    init_db()


def sha256_hex(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def solved_map():
    """flag_id -> solved_at timestamp for every solved flag."""
    rows = get_db().execute("SELECT flag_id, solved_at FROM solves").fetchall()
    return {r["flag_id"]: r["solved_at"] for r in rows}


@app.route("/")
def index():
    solved = solved_map()
    rows = []
    for f in FLAGS:
        ts = solved.get(f["id"])
        rows.append(
            {
                "id": f["id"],
                "stage": f["stage"],
                "status": "solved" if ts else "unsolved",
                "solved_at": ts or "",
            }
        )
    total = len(FLAGS)
    captured = len(solved)
    percent = round(captured / total * 100) if total else 0
    return render_template(
        "index.html",
        rows=rows,
        captured=captured,
        total=total,
        percent=percent,
    )


@app.route("/submit", methods=["POST"])
def submit():
    submission = (request.form.get("flag") or "").strip()
    if not submission:
        flash("Enter a flag string to submit.", "error")
        return redirect(url_for("index"))

    digest = sha256_hex(submission)
    # A single string can legitimately satisfy more than one flag: FLAG-08 (SSRF)
    # is solved by pulling the legacy banner, which is the same string as FLAG-02.
    matches = [f for f in FLAGS if f["sha256"] == digest]

    if not matches:
        # Do not reveal how close a wrong guess was.
        flash("Incorrect flag.", "error")
        return redirect(url_for("index"))

    db = get_db()
    solved = solved_map()
    # Award the first still-unsolved flag that this string satisfies.
    match = next((f for f in matches if f["id"] not in solved), None)
    if match is None:
        ids = ", ".join(f["id"] for f in matches)
        flash(f"{ids} already captured.", "error")
        return redirect(url_for("index"))

    solved_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    # INSERT OR IGNORE keeps timestamps idempotent even under a race.
    db.execute(
        "INSERT OR IGNORE INTO solves (flag_id, solved_at) VALUES (?, ?)",
        (match["id"], solved_at),
    )
    db.commit()
    flash(f"Captured {match['id']} — {match['stage']}!", "success")
    return redirect(url_for("index"))


@app.route("/reset", methods=["GET", "POST"])
def reset():
    if request.method == "POST":
        if (request.form.get("confirm") or "").strip() == "RESET":
            db = get_db()
            db.execute("DELETE FROM solves")
            db.commit()
            flash("Scoreboard reset — all flags marked unsolved.", "success")
        else:
            flash("Reset cancelled: type RESET exactly to confirm.", "error")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
