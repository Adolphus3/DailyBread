
import sqlite3

DATABASE = "dailybread.db"

def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def create_tables():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Bookmarks (
            bookmark_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            reference TEXT NOT NULL,
            date_saved TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES Users(user_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS JournalEntries (
            entry_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            reference TEXT,
            reflection TEXT NOT NULL,
            date_created TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES Users(user_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ReadingProgress (
            progress_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            reference TEXT NOT NULL,
            date_completed TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES Users(user_id)
        )
    """)

    connection.commit()
    connection.close()

def create_demo_user():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO Users (name, email)
        VALUES (?, ?)
    """, ("Demo User", "demo@example.com"))

    connection.commit()
    connection.close()
if __name__ == "__main__":
    create_tables()
    create_demo_user()
    print("Daily Bread database created successfully!")
