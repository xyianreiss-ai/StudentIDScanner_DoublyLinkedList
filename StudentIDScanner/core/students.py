import mysql.connector

from .db import cursor
from .validators import normalize_id


class DuplicateStudent(Exception):
    """A student with this ID is already registered."""


def _like(text):
    escaped = text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def get_student(student_id):
    with cursor() as c:
        c.execute(
            "SELECT student_id, name, section, photo_filename FROM students WHERE student_id=%s",
            (normalize_id(student_id),),
        )
        return c.fetchone()


def student_exists(student_id):
    return get_student(student_id) is not None


def list_students(search=""):
    search = (search or "").strip()
    with cursor() as c:
        c.execute(
            """SELECT student_id, name, section, photo_filename FROM students
               WHERE student_id LIKE %s OR name LIKE %s OR section LIKE %s
               ORDER BY name""",
            (_like(search),) * 3,
        )
        return c.fetchall()


def count_students():
    with cursor() as c:
        c.execute("SELECT COUNT(*) AS total FROM students")
        return c.fetchone()["total"]


def add_student(student_id, name, section, photo_filename=None):
    student_id = normalize_id(student_id)
    if student_exists(student_id):
        raise DuplicateStudent(student_id)
    try:
        with cursor(commit=True) as c:
            c.execute(
                "INSERT INTO students(student_id, name, section, photo_filename) VALUES(%s,%s,%s,%s)",
                (student_id, name, section, photo_filename),
            )
    except mysql.connector.errors.IntegrityError:
        raise DuplicateStudent(student_id)
