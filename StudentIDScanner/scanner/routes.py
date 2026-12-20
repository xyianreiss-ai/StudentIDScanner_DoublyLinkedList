"""Web QR scanner - the first page of the site. Adds attendance when a QR is scanned."""
import mysql.connector
from flask import jsonify, render_template, request, url_for

from core import attendance
from core.attendance import (DuplicateAttendance, InvalidStudentID, StudentNotFound)
from core.students import get_student
from core.validators import extract_student_id

from . import scanner_bp


def _photo(student_id):
    student = get_student(student_id)
    return student["photo_filename"] if student else None


def _with_photo(payload, student_id):
    """Attach a photo URL (a separate key - the record itself keeps its 5 exact keys)."""
    name = _photo(student_id)
    payload["photo_url"] = url_for("registration.photo", filename=name) if name else None
    return payload


@scanner_bp.route("/")
def index():
    return render_template("scanner/index.html")


@scanner_bp.route("/scan", methods=["POST"])
def scan():
    raw = (request.get_json(silent=True) or {}).get("student_id", "")
    student_id = extract_student_id(raw)
    if not student_id:
        return jsonify(success=False, code="invalid",
                       message="That QR is not a valid student ID (expected YYYY-NNNNN-BR-N)."), 400
    try:
        record = attendance.add_attendance(student_id)
        return jsonify(_with_photo(
            {"success": True, "code": "recorded", "record": record,
             "message": "Attendance recorded."}, student_id)), 201
    except StudentNotFound:
        return jsonify(success=False, code="not_registered",
                       message=f"{student_id} is not registered."), 404
    except DuplicateAttendance as dup:
        return jsonify(_with_photo(
            {"success": False, "code": "duplicate", "record": dup.record,
             "message": "Already recorded today."}, student_id)), 409
    except InvalidStudentID:
        return jsonify(success=False, code="invalid", message="Invalid student ID."), 400
    except mysql.connector.Error:
        return jsonify(success=False, code="server",
                       message="Database error. Is MySQL running?"), 503


@scanner_bp.route("/last")
def last():
    """Last scanned student (the most recent attendance record)."""
    try:
        record = attendance.last_scanned()
    except mysql.connector.Error:
        return jsonify(success=False, message="Database error."), 503
    if not record:
        return jsonify(success=True, record=None)
    return jsonify(_with_photo({"success": True, "record": record}, record["student_id"]))
