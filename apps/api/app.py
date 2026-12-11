import os
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, jsonify, request

app = Flask(__name__)
db_path = Path(os.getenv("DB_PATH", "data/storkmind.db"))
db_path.parent.mkdir(parents=True, exist_ok=True)

FIELDS = ("temperature_c", "vibration_mm_s", "current_a")

with closing(sqlite3.connect(db_path)) as db, db:
    db.execute("""
        CREATE TABLE IF NOT EXISTS measurements (
            id INTEGER PRIMARY KEY,
            recorded_at TEXT DEFAULT CURRENT_TIMESTAMP,
            temperature_c REAL NOT NULL,
            vibration_mm_s REAL NOT NULL,
            current_a REAL NOT NULL
        )
    """)


@app.get("/api/health")
def health():
    with closing(sqlite3.connect(db_path)) as db:
        db.execute("SELECT id FROM measurements LIMIT 1").fetchone()
    return jsonify(status="ok", database="SQLite")


@app.route("/api/measurements", methods=["GET", "POST"])
def measurements():
    with closing(sqlite3.connect(db_path)) as db, db:
        db.row_factory = sqlite3.Row
        if request.method == "GET":
            rows = db.execute(
                "SELECT * FROM measurements ORDER BY id DESC LIMIT 20"
            ).fetchall()
            return jsonify([dict(row) for row in rows])

        payload = request.get_json(silent=True) or {}
        if not isinstance(payload, dict):
            return jsonify(error="Un objet JSON est attendu."), 400

        values = [payload.get(field) for field in FIELDS]
        if not all(type(value) in (int, float) and abs(value) <= 1e9 for value in values):
            return jsonify(error="Les trois mesures doivent être numériques."), 400

        cursor = db.execute(
            "INSERT INTO measurements (temperature_c, vibration_mm_s, current_a) "
            "VALUES (?, ?, ?)",
            values,
        )
        return jsonify(id=cursor.lastrowid), 201