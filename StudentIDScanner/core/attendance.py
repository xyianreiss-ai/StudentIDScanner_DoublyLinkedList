"""Attendance logic shared by the scanner and the dashboard.

Every attendance record is a dict with EXACTLY these keys:
    student_id, name, section, status, timestamp   (timestamp = "YYYY-MM-DD HH:MM:SS")
A record is identified by (student_id, timestamp).
"""
import csv
import io
import os
from datetime import date, datetime, time, timedelta

import mysql.connector
from .db import cursor
from core.doubly_linked_list import DoublyLinkedList
from .validators import TS_FORMAT, is_valid_student_id, normalize_id

STATUSES = ("Present", "Late", "Absent", "Excused")
RECORD_KEYS = ("student_id", "name", "section", "status", "timestamp")
SORTABLE = ("timestamp", "student_id", "name", "section", "status")
SELECT_COLS = "student_id, name, section, status, timestamp"


class AttendanceError(Exception):
    pass


class InvalidStudentID(AttendanceError):
    pass


class InvalidStatus(AttendanceError):
    pass


class StudentNotFound(AttendanceError):
    pass


class RecordNotFound(AttendanceError):
    pass


class DuplicateAttendance(AttendanceError):
    """The student already has an attendance record for that day."""

    def __init__(self, record):
        super().__init__("duplicate attendance")
        self.record = record


# ---------------------------------------------------------------- helpers
def _to_record(row):
    rec = {k: row[k] for k in RECORD_KEYS}
    if isinstance(rec["timestamp"], datetime):
        rec["timestamp"] = rec["timestamp"].strftime(TS_FORMAT)
    return rec


def _like(text):
    escaped = text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def _day_range(day):
    start = datetime.combine(day, time.min)
    return start, start + timedelta(days=1)


def _filters(search="", status="", day=None):
    where, args = [], []
    search = (search or "").strip()
    if search:
        where.append("(student_id LIKE %s OR name LIKE %s OR section LIKE %s OR status LIKE %s)")
        args += [_like(search)] * 4
    if status in STATUSES:
        where.append("status=%s")
        args.append(status)
    if day:
        start, end = _day_range(day)
        where.append("timestamp>=%s AND timestamp<%s")
        args += [start, end]
    return (" WHERE " + " AND ".join(where)) if where else "", args


def default_status(now):
    """'Late' when LATE_AFTER (HH:MM) is configured and has passed, otherwise 'Present'."""
    cutoff = os.getenv("LATE_AFTER", "").strip()
    if cutoff:
        try:
            hour, minute = (int(x) for x in cutoff.split(":"))
            if now.time() > time(hour, minute):
                return "Late"
        except ValueError:
            pass
    return "Present"


# ------------------------------------------------------- Check Duplicate ID
def find_record_for_day(student_id, day=None):
    """Return the student's attendance record for that day (default today), or None."""
    start, end = _day_range(day or date.today())
    with cursor() as c:
        c.execute(
            f"""SELECT {SELECT_COLS} FROM attendance
                WHERE student_id=%s AND timestamp>=%s AND timestamp<%s
                ORDER BY timestamp DESC LIMIT 1""",
            (normalize_id(student_id), start, end),
        )
        row = c.fetchone()
    return _to_record(row) if row else None


# ---------------------------------------------------------- Add Attendance
def add_attendance(student_id, status=None, when=None):
    sid = normalize_id(student_id)
    if not is_valid_student_id(sid):
        raise InvalidStudentID(sid)
    when = (when or datetime.now()).replace(microsecond=0)
    status = status or default_status(when)
    if status not in STATUSES:
        raise InvalidStatus(status)

    existing = find_record_for_day(sid, when.date())
    if existing:
        raise DuplicateAttendance(existing)

    with cursor(commit=True) as c:
        c.execute("SELECT student_id, name, section FROM students WHERE student_id=%s", (sid,))
        student = c.fetchone()
        if not student:
            raise StudentNotFound(sid)
        try:
            c.execute(
                f"INSERT INTO attendance({SELECT_COLS}) VALUES(%s,%s,%s,%s,%s)",
                (student["student_id"], student["name"], student["section"], status, when),
            )
        except mysql.connector.errors.IntegrityError:
            raise DuplicateAttendance(find_record_for_day(sid, when.date()))
    return {
        "student_id": student["student_id"],
        "name": student["name"],
        "section": student["section"],
        "status": status,
        "timestamp": when.strftime(TS_FORMAT),
    }


# ------------------------------------- Display All / Search / Sort Attendance
def list_records(search="", sort="timestamp", order="desc", status="", day=None, limit=None):
    sort = sort if sort in SORTABLE else "timestamp"
    direction = "ASC" if str(order).lower() == "asc" else "DESC"
    where, args = _filters(search, status, day)
    # secondary sort (seq = insertion order) keeps results stable when rows tie
    sql = f"SELECT {SELECT_COLS} FROM attendance{where} ORDER BY {sort} {direction}, timestamp DESC, seq DESC"
    if limit:
        sql += " LIMIT %s"
        args.append(int(limit))
    with cursor() as c:
        c.execute(sql, args)
        rows = c.fetchall()

    # Store the retrieved attendance records in a doubly linked list.
    # Each node points to both its previous and next record, allowing
    # forward and backward traversal while preserving the SQL sort order.
    records = DoublyLinkedList()
    for row in rows:
        records.append(_to_record(row))
    return records.traverse_forward()


# -------------------------------------------------------- Count Attendance
def count_records(search="", status="", day=None):
    where, args = _filters(search, status, day)
    with cursor() as c:
        c.execute(f"SELECT COUNT(*) AS total FROM attendance{where}", args)
        return c.fetchone()["total"]


def count_by_status(search="", day=None):
    where, args = _filters(search, "", day)
    with cursor() as c:
        c.execute(f"SELECT status, COUNT(*) AS total FROM attendance{where} GROUP BY status", args)
        found = {r["status"]: r["total"] for r in c.fetchall()}
    return {s: found.get(s, 0) for s in STATUSES}


# -------------------------------------------------------- Update / Delete
def _require_record(c, student_id, timestamp):
    c.execute(
        "SELECT student_id FROM attendance WHERE student_id=%s AND timestamp=%s",
        (normalize_id(student_id), timestamp),
    )
    if not c.fetchone():
        raise RecordNotFound()


def update_status(student_id, timestamp, status):
    if status not in STATUSES:
        raise InvalidStatus(status)
    with cursor(commit=True) as c:
        _require_record(c, student_id, timestamp)
        c.execute(
            "UPDATE attendance SET status=%s WHERE student_id=%s AND timestamp=%s",
            (status, normalize_id(student_id), timestamp),
        )


def delete_record(student_id, timestamp):
    with cursor(commit=True) as c:
        _require_record(c, student_id, timestamp)
        c.execute(
            "DELETE FROM attendance WHERE student_id=%s AND timestamp=%s",
            (normalize_id(student_id), timestamp),
        )


# --------------------------------------------------------- Display Last Scanned
def last_scanned():
    records = list_records(sort="timestamp", order="desc", limit=1)
    return records[0] if records else None


# ------------------------------------------------------------------ Export
def _safe_cell(value):
    value = str(value)
    return "'" + value if value[:1] in ("=", "+", "-", "@") else value


def export_csv(records):
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(RECORD_KEYS)
    for r in records:
        writer.writerow([_safe_cell(r[k]) if k in ("name", "section") else r[k] for k in RECORD_KEYS])
    return "\ufeff" + out.getvalue()  # BOM so Excel reads names with Ñ/é correctly


# --------------------------------------------------------------- Dashboard
def dashboard_stats():
    today = date.today()
    start, end = _day_range(today)
    with cursor() as c:
        c.execute("SELECT COUNT(*) AS n FROM students")
        total_students = c.fetchone()["n"]

        c.execute("SELECT COUNT(*) AS n FROM attendance")
        total_records = c.fetchone()["n"]

        c.execute(
            "SELECT status, COUNT(*) AS n FROM attendance WHERE timestamp>=%s AND timestamp<%s GROUP BY status",
            (start, end),
        )
        found = {r["status"]: r["n"] for r in c.fetchall()}
        today_counts = {s: found.get(s, 0) for s in STATUSES}

        c.execute(
            "SELECT COUNT(DISTINCT student_id) AS n FROM attendance WHERE timestamp>=%s AND timestamp<%s",
            (start, end),
        )
        recorded_today = c.fetchone()["n"]

        c.execute(
            """SELECT section, status, COUNT(*) AS n FROM attendance
               WHERE timestamp>=%s AND timestamp<%s GROUP BY section, status ORDER BY section""",
            (start, end),
        )
        sections = {}
        for r in c.fetchall():
            row = sections.setdefault(r["section"], {s: 0 for s in STATUSES} | {"total": 0})
            row[r["status"]] = r["n"]
            row["total"] += r["n"]

        first_day = today - timedelta(days=6)
        c.execute(
            """SELECT DATE(timestamp) AS d, COUNT(*) AS n FROM attendance
               WHERE timestamp>=%s AND timestamp<%s AND status IN ('Present','Late') GROUP BY DATE(timestamp)""",
            (datetime.combine(first_day, time.min), end),
        )
        per_day = {r["d"]: r["n"] for r in c.fetchall()}

    week = []
    for i in range(7):
        d = first_day + timedelta(days=i)
        week.append({"label": d.strftime("%a"), "date": d.isoformat(), "count": per_day.get(d, 0)})
    peak = max([w["count"] for w in week] + [1])
    for w in week:
        w["pct"] = round(100 * w["count"] / peak)

    attended = today_counts["Present"] + today_counts["Late"]
    return {
        "total_students": total_students,
        "total_records": total_records,
        "today_total": sum(today_counts.values()),
        "today_counts": today_counts,
        "not_yet_recorded": max(total_students - recorded_today, 0),
        "attendance_rate": round(100 * attended / total_students) if total_students else 0,
        "sections": sections,
        "week": week,
        "recent": list_records(limit=10),
        "today": today.isoformat(),
    }
