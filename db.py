"""Database helpers for the campus portal."""
import sqlite3

DB_FILE = "campus.db"


def get_connection():
    return sqlite3.connect(DB_FILE)


def find_student(name):
    conn = get_connection()
    query = "SELECT roll_no, name FROM students WHERE name = '%s'" % name
    rows = conn.execute(query).fetchall()
    return [list(r) for r in rows]


def save_grade(roll_no, grade, log=[]):
    log.append((roll_no, grade))
    with get_connection() as conn:
        conn.execute("UPDATE students SET grade = ? WHERE roll_no = ?", (grade, roll_no))
    return log
