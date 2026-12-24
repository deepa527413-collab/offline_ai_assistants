
import sqlite3
from datetime import datetime

DB_NAME = "assistant.db"


def connect():
    return sqlite3.connect(DB_NAME)


def initialize_db():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_text TEXT,
            assistant_text TEXT,
            created_at TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            note TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_history(user_text, assistant_text):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO history
        (user_text, assistant_text, created_at)
        VALUES (?, ?, ?)
    """, (
        user_text,
        assistant_text,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()


def get_history():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT user_text, assistant_text, created_at
        FROM history
        ORDER BY id DESC
        LIMIT 50
    """)

    records = cursor.fetchall()
    conn.close()
    return records


def save_note(note):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO notes (note, created_at)
        VALUES (?, ?)
    """, (
        note,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()


def get_notes():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, note, created_at
        FROM notes
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    conn.close()
    return records


def update_note(note_id, new_note):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE notes
        SET note = ?
        WHERE id = ?
    """, (new_note, note_id))

    conn.commit()
    updated = cursor.rowcount
    conn.close()
    return updated


def delete_note(note_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM notes
        WHERE id = ?
    """, (note_id,))

    conn.commit()
    deleted = cursor.rowcount
    conn.close()
    return deleted