from flask import Flask, request, jsonify
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

def connect_db():
    return sqlite3.connect("users.db")

@app.route("/")
def home():
    return jsonify({"message": "My Private Test Server is running"})

@app.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")

    if not username or len(password) < 8:
        return jsonify({"error": "Username required; password must be 8+ characters"}), 400

    with connect_db() as db:
        try:
            db.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, generate_password_hash(password))
            )
        except sqlite3.IntegrityError:
            return jsonify({"error": "Username already exists"}), 409

    return jsonify({"message": "Registration successful"}), 201

@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")

    with connect_db() as db:
        user = db.execute(
            "SELECT password FROM users WHERE username = ?",
            (username,)
        ).fetchone()

    if user and check_password_hash(user[0], password):
        return jsonify({"message": "Login successful"})

    return jsonify({"error": "Invalid username or password"}), 401

with connect_db() as db:
    db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
