
import os
import time
import sqlite3
from datetime import timedelta

from flask import (
    Flask, render_template, request,
    jsonify, session, redirect, url_for
)
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
from google import genai
from google.genai import types
from dotenv import load_dotenv


# -------------------------------
# INITIALIZATION
# -------------------------------

load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY")

if not app.secret_key:
    raise ValueError("SECRET_KEY missing in .env file")

app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=30)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY missing in .env file")

client = genai.Client(api_key=API_KEY)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "database.db")


# -------------------------------
# AI INSTRUCTIONS
# -------------------------------

SYSTEM_INSTRUCTION = """
You are Nova AI, a helpful, intelligent and friendly AI assistant.

Communicate naturally, just like a helpful human assistant.

1. Answer directly according to the user's question.
2. Use simple, clear English.
3. Organize longer answers into meaningful sections.
4. Use headings when useful.
5. Highlight important concepts using bold formatting.
6. Use bullet points when necessary.
7. Use tables for comparisons.
8. Explain technical topics step by step.
9. Give practical examples whenever useful.
10. Keep simple answers short and detailed answers organized.
11. Avoid unnecessary introductions and repetition.
12. Answer follow-up questions using conversation history.

Return standard Markdown.
Never escape Markdown formatting characters with backslashes.
Never return HTML.
Do not put the entire answer inside a code block.
"""


# -------------------------------
# DATABASE
# -------------------------------

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS chats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(chat_id) REFERENCES chats(id)
        )
    """)

    conn.commit()
    conn.close()


init_db()


# -------------------------------
# PAGE ROUTES
# -------------------------------

@app.route("/")
def home():
    # Show login if user is not authenticated
    if "user_id" not in session:
        return render_template("login.html")

    return render_template("index.html")



@app.route("/login")
def login_page():
    if "user_id" in session:
        return redirect(url_for("home"))

    return render_template("login.html")



@app.route("/register")
def register_page():
    if "user_id" in session:
        return redirect(url_for("home"))

    return render_template("register.html")


# Browser logout: clears the old session and displays login
@app.route("/logout", methods=["GET"])
def logout_page():
    session.clear()
    return redirect(url_for("login_page"))


# -------------------------------
# REGISTER API
# -------------------------------

@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    username = data.get("username", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not username or not email or not password:
        return jsonify({
            "error": "Please fill in all fields."
        }), 400

    if len(password) < 8:
        return jsonify({
            "error": "Password must contain at least 8 characters."
        }), 400

    hashed_password = generate_password_hash(password)

    conn = get_db()

    try:
        cursor = conn.execute("""
            INSERT INTO users (username, email, password)
            VALUES (?, ?, ?)
        """, (username, email, hashed_password))

        conn.commit()

        session.clear()
        session.permanent = True
        session["user_id"] = cursor.lastrowid
        session["username"] = username

        return jsonify({
            "message": "Registration successful.",
            "username": username
        })

    except sqlite3.IntegrityError:
        return jsonify({
            "error": "This email is already registered."
        }), 409

    finally:
        conn.close()


# -------------------------------
# LOGIN API
# -------------------------------

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({
            "error": "Enter your email and password."
        }), 400

    conn = get_db()

    try:
        user = conn.execute("""
            SELECT * FROM users WHERE email = ?
        """, (email,)).fetchone()
    finally:
        conn.close()

    if user and check_password_hash(user["password"], password):
        session.clear()
        session.permanent = True
        session["user_id"] = user["id"]
        session["username"] = user["username"]

        return jsonify({
            "message": "Login successful.",
            "username": user["username"]
        })

    return jsonify({
        "error": "Invalid email or password."
    }), 401


# -------------------------------
# CURRENT USER
# -------------------------------

@app.route("/api/me")
def current_user():
    if "user_id" not in session:
        return jsonify({"logged_in": False}), 401

    return jsonify({
        "logged_in": True,
        "username": session.get("username")
    })


# -------------------------------
# LOGOUT API
# -------------------------------

@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()

    return jsonify({
        "message": "Logged out successfully."
    })


# -------------------------------
# SAVED CHATS
# -------------------------------

@app.route("/api/chats", methods=["GET"])
def get_chats():
    if "user_id" not in session:
        return jsonify({"error": "Please log in."}), 401

    conn = get_db()

    try:
        chats = conn.execute("""
            SELECT id, title, created_at
            FROM chats
            WHERE user_id = ?
            ORDER BY id DESC
        """, (session["user_id"],)).fetchall()

        return jsonify([dict(chat) for chat in chats])

    finally:
        conn.close()


# -------------------------------
# GET CHAT MESSAGES
# -------------------------------

@app.route("/api/chats/<int:chat_id>", methods=["GET"])
def get_chat_messages(chat_id):
    if "user_id" not in session:
        return jsonify({"error": "Please log in."}), 401

    conn = get_db()

    try:
        chat = conn.execute("""
            SELECT id, title
            FROM chats
            WHERE id = ? AND user_id = ?
        """, (chat_id, session["user_id"])).fetchone()

        if not chat:
            return jsonify({"error": "Chat not found."}), 404

        messages = conn.execute("""
            SELECT role, content
            FROM messages
            WHERE chat_id = ?
            ORDER BY id ASC
        """, (chat_id,)).fetchall()

        return jsonify({
            "chat": dict(chat),
            "messages": [dict(message) for message in messages]
        })

    finally:
        conn.close()


# -------------------------------
# DELETE CHAT
# -------------------------------

@app.route("/api/chats/<int:chat_id>", methods=["DELETE"])
def delete_chat(chat_id):
    if "user_id" not in session:
        return jsonify({"error": "Please log in."}), 401

    conn = get_db()

    try:
        chat = conn.execute("""
            SELECT id FROM chats
            WHERE id = ? AND user_id = ?
        """, (chat_id, session["user_id"])).fetchone()

        if not chat:
            return jsonify({"error": "Chat not found."}), 404

        conn.execute(
            "DELETE FROM messages WHERE chat_id = ?",
            (chat_id,)
        )

        conn.execute("""
            DELETE FROM chats
            WHERE id = ? AND user_id = ?
        """, (chat_id, session["user_id"]))

        conn.commit()

        return jsonify({
            "message": "Chat deleted successfully."
        })

    finally:
        conn.close()


# -------------------------------
# GEMINI AI RESPONSE
# -------------------------------

MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash"
]


def generate_ai_response(contents):
    for model in MODELS:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        temperature=0.7,
                        max_output_tokens=4096
                    )
                )

                if response.text:
                    return response.text

            except Exception as error:
                print("Gemini error:", error)

                error_message = str(error)

                temporary_errors = [
                    "503",
                    "UNAVAILABLE",
                    "429",
                    "RESOURCE_EXHAUSTED",
                    "500",
                    "INTERNAL"
                ]

                if any(code in error_message for code in temporary_errors):
                    time.sleep(2 * (attempt + 1))
                else:
                    break

    raise Exception("AI service temporarily unavailable.")


# -------------------------------
# CHAT API
# -------------------------------

@app.route("/chat", methods=["POST"])
def chat():
    if "user_id" not in session:
        return jsonify({"error": "Please log in."}), 401

    data = request.get_json(silent=True) or {}

    message = data.get("message", "").strip()
    chat_id = data.get("chat_id")

    if not message:
        return jsonify({"error": "Please enter a message."}), 400

    conn = get_db()
    user_id = session["user_id"]

    try:
        # Create a new chat
        if not chat_id:
            title = message[:45]

            cursor = conn.execute("""
                INSERT INTO chats (user_id, title)
                VALUES (?, ?)
            """, (user_id, title))

            chat_id = cursor.lastrowid

        else:
            chat = conn.execute("""
                SELECT id FROM chats
                WHERE id = ? AND user_id = ?
            """, (chat_id, user_id)).fetchone()

            if not chat:
                return jsonify({"error": "Chat not found."}), 404

        # Load previous messages
        previous_messages = conn.execute("""
            SELECT role, content
            FROM messages
            WHERE chat_id = ?
            ORDER BY id DESC
            LIMIT 20
        """, (chat_id,)).fetchall()

        previous_messages = list(reversed(previous_messages))

        contents = []

        for item in previous_messages:
            contents.append(
                types.Content(
                    role=item["role"],
                    parts=[
                        types.Part.from_text(text=item["content"])
                    ]
                )
            )

        contents.append(
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=message)
                ]
            )
        )

        # Generate AI response
        reply = generate_ai_response(contents)

        # Save messages
        conn.execute("""
            INSERT INTO messages (chat_id, role, content)
            VALUES (?, ?, ?)
        """, (chat_id, "user", message))

        conn.execute("""
            INSERT INTO messages (chat_id, role, content)
            VALUES (?, ?, ?)
        """, (chat_id, "model", reply))

        conn.commit()

        return jsonify({
            "reply": reply,
            "chat_id": chat_id
        })

    except Exception as error:
        print("Chat error:", error)
        conn.rollback()

        return jsonify({
            "error": "Nova AI is temporarily unavailable. Please try again."
        }), 503

    finally:
        conn.close()


# -------------------------------
# RUN APPLICATION
# -------------------------------

if __name__ == "__main__":
    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
