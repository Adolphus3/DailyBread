

from flask import Flask, render_template, request, redirect, url_for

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
DEMO_USER_ID = 1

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
            url = f"https://api.youversion.com/v1/bibles/3034/passages/{reference}"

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
    """, (DEMO_USER_ID,)).fetchall()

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
    DEMO_USER_ID,
    reference,
    date.today().isoformat(),
    DEMO_USER_ID,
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
    """, (bookmark_id, DEMO_USER_ID))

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
    """, (DEMO_USER_ID,)).fetchall()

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
            DEMO_USER_ID,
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
    """, (entry_id, DEMO_USER_ID))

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
            """, (reference or None, reflection, entry_id, DEMO_USER_ID))

            connection.commit()
            connection.close()
            return redirect(url_for("journal"))

    entry = connection.execute("""
        SELECT entry_id, reference, reflection
        FROM JournalEntries
        WHERE entry_id = ? AND user_id = ?
    """, (entry_id, DEMO_USER_ID)).fetchone()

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
    """, (DEMO_USER_ID,)).fetchall()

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
            DEMO_USER_ID,
            reference,
            date.today().isoformat(),
            DEMO_USER_ID,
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
    """, (progress_id, DEMO_USER_ID))

    connection.commit()
    connection.close()

    return redirect(url_for("progress"))

if __name__ == "__main__":
    app.run(debug=True)
