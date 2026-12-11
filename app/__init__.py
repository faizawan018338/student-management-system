import os
import sqlite3
from flask import Flask, g, jsonify, render_template, request

SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    course TEXT NOT NULL,
    age INTEGER NOT NULL
);
"""


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["DATABASE"] = db_path or os.environ.get("DATABASE_PATH", "students.db")
    app.config["APP_VERSION"] = os.environ.get("APP_VERSION", "1.0")

    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(_exc):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    with app.app_context():
        get_db().executescript(SCHEMA)
        get_db().commit()

    def validate(data):
        if not data:
            return "JSON body required"
        for f in ("name", "email", "course", "age"):
            if f not in data or str(data[f]).strip() == "":
                return f"'{f}' is required"
        try:
            if int(data["age"]) <= 0:
                return "'age' must be positive"
        except (ValueError, TypeError):
            return "'age' must be a number"
        return None

    @app.route("/")
    def index():
        return render_template("index.html", version=app.config["APP_VERSION"])

    @app.route("/health")
    def health():
        return jsonify(status="ok", version=app.config["APP_VERSION"])

    # CREATE
    @app.route("/api/students", methods=["POST"])
    def add_student():
        data = request.get_json(silent=True)
        err = validate(data)
        if err:
            return jsonify(error=err), 400
        db = get_db()
        try:
            cur = db.execute(
                "INSERT INTO students (name, email, course, age) VALUES (?, ?, ?, ?)",
                (data["name"].strip(), data["email"].strip(), data["course"].strip(), int(data["age"])),
            )
            db.commit()
        except sqlite3.IntegrityError:
            return jsonify(error="Email already exists"), 409
        row = db.execute("SELECT * FROM students WHERE id = ?", (cur.lastrowid,)).fetchone()
        return jsonify(dict(row)), 201

    # READ ALL (optional search: /api/students?q=ali)
    @app.route("/api/students", methods=["GET"])
    def list_students():
        q = request.args.get("q", "").strip()
        if q:
            like = f"%{q}%"
            rows = get_db().execute(
                "SELECT * FROM students WHERE name LIKE ? OR course LIKE ? ORDER BY id",
                (like, like),
            ).fetchall()
        else:
            rows = get_db().execute("SELECT * FROM students ORDER BY id").fetchall()
        return jsonify([dict(r) for r in rows])

    # READ ONE
    @app.route("/api/students/<int:sid>", methods=["GET"])
    def get_student(sid):
        row = get_db().execute("SELECT * FROM students WHERE id = ?", (sid,)).fetchone()
        if row is None:
            return jsonify(error="Student not found"), 404
        return jsonify(dict(row))

    # UPDATE
    @app.route("/api/students/<int:sid>", methods=["PUT"])
    def update_student(sid):
        data = request.get_json(silent=True)
        err = validate(data)
        if err:
            return jsonify(error=err), 400
        db = get_db()
        try:
            cur = db.execute(
                "UPDATE students SET name=?, email=?, course=?, age=? WHERE id=?",
                (data["name"].strip(), data["email"].strip(), data["course"].strip(), int(data["age"]), sid),
            )
            db.commit()
        except sqlite3.IntegrityError:
            return jsonify(error="Email already exists"), 409
        if cur.rowcount == 0:
            return jsonify(error="Student not found"), 404
        row = db.execute("SELECT * FROM students WHERE id = ?", (sid,)).fetchone()
        return jsonify(dict(row))

    # DELETE
    @app.route("/api/students/<int:sid>", methods=["DELETE"])
    def delete_student(sid):
        db = get_db()
        cur = db.execute("DELETE FROM students WHERE id = ?", (sid,))
        db.commit()
        if cur.rowcount == 0:
            return jsonify(error="Student not found"), 404
        return jsonify(message="Student deleted")

    return app
