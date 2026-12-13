from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, render_template, request, redirect, url_for
from flask import session
from flask_wtf.csrf import CSRFProtect
from database import create_tables, add_password_column
import os
import requests
from dotenv import load_dotenv
from database import get_connection
from datetime import date
load_dotenv()
app_key = os.getenv("YVP_APP_KEY")
headers = {
    "X-YVP-App-Key": app_key
}
app = Flask(__name__)
create_tables()
add_password_column()

app.secret_key = os.environ["SECRET_KEY"]
csrf = CSRFProtect(app)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.getenv("RENDER") == "true"

DEMO_USER_ID = 1
def get_current_user_id():
    return session.get("user_id")

PUBLIC_DEMO = True

@app.before_request
def protect_private_pages():
    public_routes = {"home", "index", "read", "signup", "login", "static"}

    if request.endpoint in public_routes:
        return

    if get_current_user_id() is None:
        return redirect(url_for("login"))


def convert_reference(references):
    # Convert references to the format expected by the API
    books = {
        "john": "JHN",
        "gen": "GEN",
        "psalms": "PSA",
        "romans": "ROM",
        "mathew": "MAT",
        "mark": "MRK",
        "luke": "LUK",
    }
    reference = references.strip().lower()
    for books, code in books.items():
        if reference.startswith(books + " "):
            numbers = references[len(books):].strip()
            return code + "." + numbers.replace(":", ".")
    return None

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/read")
def read():
    passage = request.args.get("passage", "").strip()
    error = None
    scripture = None

    if passage:
        reference = convert_reference(passage)

        if reference is None:
            error = "Please enter a valid reference, such as John 3:16."
        else:
            url = f"https://api.youversion.com/v1/bibles/111/passages/{reference}"

            try:
                response = requests.get(
                    url,
                    headers=headers,
                    params={"format": "text"},
                    timeout=15
                )

                if response.status_code == 200:
                    data = response.json()
                    scripture = data.get("content")
                else:
                    error = "Unable to retrieve that passage. Please try again."

            except requests.RequestException:
                error = "Could not connect to the Bible service."
    connection = get_connection()

    bookmarks = connection.execute("""
        SELECT bookmark_id, reference, date_saved
        FROM Bookmarks
        WHERE user_id = ?
        ORDER BY bookmark_id DESC
    """, (get_current_user_id(),)).fetchall()

    connection.close()
    return render_template(
        "read.html",
        passage=passage,
        scripture=scripture,
        error=error,
        bookmarks=bookmarks
    )

@app.route("/bookmark", methods=["POST"])
def bookmark():
    reference = request.form.get("reference", "").strip()

    if reference:
        connection = get_connection()

        connection.execute("""
    INSERT INTO Bookmarks (user_id, reference, date_saved)
    SELECT ?, ?, ?
    WHERE NOT EXISTS (
        SELECT 1 FROM Bookmarks
        WHERE user_id = ? AND LOWER(reference) = LOWER(?)
    )
""", (
    get_current_user_id(),
    reference,
    date.today().isoformat(),
    get_current_user_id(),
    reference
))

        connection.commit()
        connection.close()

    return redirect(url_for("read", passage=reference))

@app.route("/bookmark/delete/<int:bookmark_id>", methods=["POST"])
def delete_bookmark(bookmark_id):
    connection = get_connection()

    connection.execute("""
        DELETE FROM Bookmarks
        WHERE bookmark_id = ? AND user_id = ?
    """, (bookmark_id, get_current_user_id()))

    connection.commit()
    connection.close()

    return redirect(url_for("read"))

@app.route("/journal")
def journal():
    connection = get_connection()

    entries = connection.execute("""
        SELECT entry_id, reference, reflection, date_created
        FROM JournalEntries
        WHERE user_id = ?
        ORDER BY entry_id DESC
    """, (get_current_user_id(),)).fetchall()

    connection.close()
    return render_template("journal.html", entries=entries)

@app.route("/journal/save", methods=["POST"])
def save_journal():
    reflection = request.form.get("reflection", "").strip()
    reference = request.form.get("reference", "").strip()

    if reflection:
        connection = get_connection()

        connection.execute("""
            INSERT INTO JournalEntries
            (user_id, reference, reflection, date_created)
            VALUES (?, ?, ?, ?)
        """, (
            get_current_user_id(),
            reference if reference else None,
            reflection,
            date.today().isoformat()
        ))

        connection.commit()
        connection.close()

    return redirect(url_for("journal"))

@app.route("/journal/delete/<int:entry_id>", methods=["POST"])
def delete_journal(entry_id):
    connection = get_connection()

    connection.execute("""
        DELETE FROM JournalEntries
        WHERE entry_id = ? AND user_id = ?
    """, (entry_id, get_current_user_id()))

    connection.commit()
    connection.close()

    return redirect(url_for("journal"))

@app.route("/journal/edit/<int:entry_id>", methods=["GET", "POST"])
def edit_journal(entry_id):
    connection = get_connection()

    if request.method == "POST":
        reflection = request.form.get("reflection", "").strip()
        reference = request.form.get("reference", "").strip()

        if reflection:
            connection.execute("""
                UPDATE JournalEntries
                SET reference = ?, reflection = ?
                WHERE entry_id = ? AND user_id = ?
            """, (reference or None, reflection, entry_id, get_current_user_id()))

            connection.commit()
            connection.close()
            return redirect(url_for("journal"))

    entry = connection.execute("""
        SELECT entry_id, reference, reflection
        FROM JournalEntries
        WHERE entry_id = ? AND user_id = ?
    """, (entry_id, get_current_user_id())).fetchone()

    connection.close()

    if entry is None:
        return "Journal entry not found", 404

    return render_template("edit_journal.html", entry=entry)



@app.route("/progress")
def progress():
    connection = get_connection()

    readings = connection.execute("""
        SELECT progress_id, reference, date_completed
        FROM ReadingProgress
        WHERE user_id = ?
        ORDER BY progress_id DESC
    """, (get_current_user_id(),)).fetchall()

    connection.close()

    return render_template("progress.html", readings=readings)


@app.route("/progress/complete", methods=["POST"])
def mark_as_read():
    reference = request.form.get("reference", "").strip()

    if reference:
        connection = get_connection()

        connection.execute("""
            INSERT INTO ReadingProgress
            (user_id, reference, date_completed)
            SELECT ?, ?, ?
            WHERE NOT EXISTS (
                SELECT 1 FROM ReadingProgress
                WHERE user_id = ?
                AND LOWER(reference) = LOWER(?)
            )
        """, (
            get_current_user_id(),
            reference,
            date.today().isoformat(),
            get_current_user_id(),
            reference
        ))

        connection.commit()
        connection.close()

    return redirect(url_for("progress"))

@app.route("/progress/delete/<int:progress_id>", methods=["POST"])
def delete_progress(progress_id):
    connection = get_connection()

    connection.execute("""
        DELETE FROM ReadingProgress
        WHERE progress_id = ? AND user_id = ?
    """, (progress_id, get_current_user_id()))

    connection.commit()
    connection.close()

    return redirect(url_for("progress"))


@app.route("/signup", methods=["GET", "POST"])
def signup():
    error = None

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            error = "Please fill out all fields."

        elif len(password) < 8:
            error = "Your password must be at least 8 characters."

        else:
            connection = get_connection()

            existing_user = connection.execute(
                "SELECT user_id FROM Users WHERE email = ?",
                (email,)
            ).fetchone()

            if existing_user:
                error = "An account with this email already exists."
            else:
                password_hash = generate_password_hash(password)

                connection.execute("""
                    INSERT INTO Users (name, email, password_hash)
                    VALUES (?, ?, ?)
                """, (name, email, password_hash))

                connection.commit()
                connection.close()

                return redirect(url_for("login"))

            connection.close()

    return render_template("signup.html", error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_connection()

        user = connection.execute("""
            SELECT user_id, name, password_hash
            FROM Users
            WHERE email = ?
        """, (email,)).fetchone()

        connection.close()

        if user and user["password_hash"] and check_password_hash(
            user["password_hash"], password
        ):
            session.clear()
            session["user_id"] = user["user_id"]
            session["name"] = user["name"]

            return redirect(url_for("read"))

        error = "Incorrect email or password."

    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
