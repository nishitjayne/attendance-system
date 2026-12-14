"""Face attendance: enrol people with a webcam, then mark them present as they walk up."""
import csv
import io
import sqlite3
import threading
from contextlib import closing
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
from flask import Flask, Response, jsonify, render_template, request

from faces import Faces, best_match


class Refuse(Exception):
    pass


def create_app(db_path=Path(__file__).parent / "attendance.db", faces=None):
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024
    app.config["MAX_FORM_MEMORY_SIZE"] = 64 * 1024
    faces = faces or Faces()
    lock = threading.Lock()  # the OpenCV models are not safe to share between requests

    def connect():
        db = sqlite3.connect(db_path)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        return closing(db)

    with connect() as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS people (roll TEXT PRIMARY KEY, name TEXT NOT NULL, vectors BLOB NOT NULL)")
        db.execute("""CREATE TABLE IF NOT EXISTS attendance (
            day TEXT NOT NULL, roll TEXT NOT NULL REFERENCES people(roll) ON DELETE CASCADE, time TEXT NOT NULL,
            PRIMARY KEY (day, roll))""")

    def read_faces(upload):
        image = cv2.imdecode(np.frombuffer(upload.read(), np.uint8), cv2.IMREAD_COLOR)
        if image is None:
            raise Refuse("That is not a picture")
        biggest = max(image.shape[:2])
        if biggest > 960:
            image = cv2.resize(image, None, fx=960 / biggest, fy=960 / biggest)
        with lock:
            return faces.read(image)

    def known_people(db):
        return [(r["roll"], r["name"], np.frombuffer(r["vectors"], np.float32).reshape(-1, 128)) for r in db.execute("SELECT * FROM people")]

    def day_rows(db):
        day = datetime.now().strftime("%Y-%m-%d")
        rows = db.execute("SELECT p.roll, p.name, a.time FROM people p LEFT JOIN attendance a ON a.roll = p.roll AND a.day = ? ORDER BY a.time IS NULL, a.time, p.roll", (day,))
        return day, [dict(r) for r in rows]

    @app.before_request
    def same_site_only():
        if request.method != "GET" and request.headers.get("Sec-Fetch-Site", "same-origin") != "same-origin":
            return jsonify(error="Open the page itself to do that"), 403

    @app.errorhandler(Refuse)
    def refused(problem):
        return jsonify(error=str(problem)), 400

    @app.get("/")
    def home():
        return render_template("home.html")

    @app.get("/api/today")
    def today():
        with connect() as db:
            day, rows = day_rows(db)
        return jsonify(day=day, people=rows)

    @app.post("/api/people")
    def enrol():
        name, roll = request.form.get("name", "").strip(), request.form.get("roll", "").strip()
        if not (0 < len(name) <= 80 and 0 < len(roll) <= 20):
            raise Refuse("Enter a name and a roll number")
        vectors = []
        for photo in request.files.getlist("photos")[:10]:
            found = read_faces(photo)
            if len(found) > 1:
                raise Refuse("Only one person in front of the camera, please")
            vectors += [vector for _, vector in found]
        if len(vectors) < 3:
            raise Refuse("Could not see the face clearly. Face the light and try again")
        vectors = np.array(vectors, np.float32)
        with connect() as db, db:
            if db.execute("SELECT 1 FROM people WHERE roll = ?", (roll,)).fetchone():
                raise Refuse(f"Roll number {roll} is already enrolled")
            twin = best_match(vectors.mean(axis=0) / np.linalg.norm(vectors.mean(axis=0)), known_people(db))
            if twin:
                raise Refuse(f"This face is already enrolled as {twin[1]}")
            db.execute("INSERT INTO people VALUES (?, ?, ?)", (roll, name, vectors.tobytes()))
        return jsonify(ok=True), 201

    @app.delete("/api/people/<roll>")
    def remove(roll):
        with connect() as db, db:
            gone = db.execute("DELETE FROM people WHERE roll = ?", (roll,)).rowcount
        return ("", 204) if gone else (jsonify(error="No such person"), 404)

    @app.post("/api/mark")
    def mark():
        if "photo" not in request.files:
            raise Refuse("No picture was sent")
        found = read_faces(request.files["photo"])
        now = datetime.now()
        seen = []
        with connect() as db, db:
            people = known_people(db)
            for box, vector in found:
                match = best_match(vector, people)
                seen.append({"box": box, "name": match[1] if match else None})
                if match:
                    db.execute("INSERT OR IGNORE INTO attendance VALUES (?, ?, ?)", (now.strftime("%Y-%m-%d"), match[0], now.strftime("%H:%M:%S")))
        return jsonify(faces=seen)

    @app.get("/today.csv")
    def download():
        with connect() as db:
            day, rows = day_rows(db)
        out = io.StringIO()
        writer = csv.writer(out)
        writer.writerow(["Roll", "Name", "Status", "Time"])
        # a leading quote stops Excel running a name like "=1+1" as a formula
        safe = lambda text: "'" + text if text[:1] in "=+-@" else text
        for r in rows:
            writer.writerow([safe(r["roll"]), safe(r["name"]), "Present" if r["time"] else "Absent", r["time"] or ""])
        return Response("﻿" + out.getvalue(), mimetype="text/csv", headers={"Content-Disposition": f"attachment; filename=attendance-{day}.csv"})

    return app


if __name__ == "__main__":
    create_app().run(port=5000)
