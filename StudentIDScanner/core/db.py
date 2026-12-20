import os
from contextlib import contextmanager

import mysql.connector
from dotenv import load_dotenv
load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _settings(with_database=True):
    cfg = {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": int(os.getenv("DB_PORT", "3306")),
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD", "1234567890"),
        "charset": "utf8mb4",
    }
    if with_database:
        cfg["database"] = os.getenv("DB_NAME", "student_attendance")
    return cfg


def get_db():
    return mysql.connector.connect(**_settings())


@contextmanager
def cursor(commit=False):
    """Yield a dict cursor. Commits on success when commit=True, rolls back on error."""
    db = get_db()
    c = db.cursor(dictionary=True)
    try:
        yield c
        if commit:
            db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        c.close()
        db.close()


def init_db():
    """Create the database and tables from database.sql if they do not exist yet."""
    with open(os.path.join(BASE_DIR, "database.sql"), encoding="utf-8") as f:
        script = f.read()
    db_name = os.getenv("DB_NAME", "student_attendance")
    script = script.replace("student_attendance", db_name)
    # drop "-- comment" lines first so a ';' inside a comment can't split a statement
    script = "\n".join(ln for ln in script.splitlines() if not ln.strip().startswith("--"))
    db = mysql.connector.connect(**_settings(with_database=False))
    try:
        c = db.cursor()
        for statement in script.split(";"):
            statement = statement.strip()
            if statement:
                c.execute(statement)
        db.commit()
        c.close()
    finally:
        db.close()
