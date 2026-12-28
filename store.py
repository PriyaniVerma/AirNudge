"""Saves testers' choices in one small file, airnudge.db. Never upload that file."""
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

DB = Path(__file__).with_name("airnudge.db")
IST = timezone(timedelta(hours=5, minutes=30))


@contextmanager
def connect():
    db = sqlite3.connect(DB, timeout=10)
    db.row_factory = sqlite3.Row
    try:
        with db:
            yield db
    finally:
        db.close()


def setup():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS people(
            id INTEGER PRIMARY KEY AUTOINCREMENT, chat INTEGER UNIQUE, city TEXT, lang TEXT,
            style TEXT, remind INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS tips(
            id INTEGER PRIMARY KEY AUTOINCREMENT, person INTEGER, kind TEXT, style TEXT,
            how TEXT, sent TEXT, answer TEXT);
        CREATE UNIQUE INDEX IF NOT EXISTS once_a_day
            ON tips(person, kind, substr(sent, 1, 10)) WHERE how = 'timed';""")


def get(chat):
    with connect() as db:
        return db.execute("SELECT * FROM people WHERE chat=?", (chat,)).fetchone()


def join(chat, lang):
    """Adds a person who agreed. Keeps the two message styles evenly split."""
    with connect() as db:
        count = dict(db.execute("SELECT style, COUNT(*) FROM people GROUP BY style").fetchall())
        style = "friendly" if count.get("friendly", 0) < count.get("plain", 0) else "plain"
        db.execute("INSERT OR IGNORE INTO people(chat, city, lang, style) VALUES(?,?,?,?)",
                   (chat, "delhi", lang, style))


def change(chat, column, value):
    assert column in ("city", "lang", "remind")
    with connect() as db:
        db.execute(f"UPDATE people SET {column}=? WHERE chat=?", (value, chat))


def delete(chat):
    with connect() as db:
        db.execute("DELETE FROM tips WHERE person IN (SELECT id FROM people WHERE chat=?)", (chat,))
        db.execute("DELETE FROM people WHERE chat=?", (chat,))


def wants_tips():
    with connect() as db:
        return db.execute("SELECT * FROM people WHERE remind=1").fetchall()


def add_tip(person, kind, style, how):
    """Returns the tip's number, or None if today's timed tip was already sent."""
    with connect() as db:
        row = db.execute("INSERT OR IGNORE INTO tips(person, kind, style, how, sent) VALUES(?,?,?,?,?)",
                         (person["id"], kind, style, how, datetime.now(IST).isoformat(timespec="seconds")))
        return row.lastrowid if row.rowcount else None


def drop_tip(tip):
    with connect() as db:
        db.execute("DELETE FROM tips WHERE id=?", (tip,))


def answer(tip, chat, value):
    """Saves only the first tap, and only from the person who got the tip."""
    with connect() as db:
        return db.execute("UPDATE tips SET answer=? WHERE id=? AND answer IS NULL AND person="
                          "(SELECT id FROM people WHERE chat=?)", (value, tip, chat)).rowcount == 1
