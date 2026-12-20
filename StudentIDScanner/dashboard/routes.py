"""Dashboard: attendance statistics + records (display, search, sort, add, update, delete, export)."""
from datetime import datetime

from flask import Response, flash, redirect, render_template, request, url_for

from core import attendance
from core.attendance import (STATUSES, DuplicateAttendance, InvalidStatus, InvalidStudentID,
                             RecordNotFound, SORTABLE, StudentNotFound)
from core.students import list_students
from core.validators import parse_timestamp

from . import dashboard_bp


def _filters_from(args):
    sort = args.get("sort", "timestamp")
    day = None
    if args.get("date"):
        try:
            day = datetime.strptime(args["date"], "%Y-%m-%d").date()
        except ValueError:
            day = None
    return {
        "search": args.get("search", "").strip(),
        "sort": sort if sort in SORTABLE else "timestamp",
        "order": "asc" if args.get("order") == "asc" else "desc",
        "status": args.get("status", "") if args.get("status") in STATUSES else "",
        "day": day,
    }


def _back():
    """Return to the records page with the same filters the user had."""
    nxt = request.form.get("next", "")
    if nxt.startswith("/dashboard/records"):
        return redirect(nxt)
    return redirect(url_for("dashboard.records"))


@dashboard_bp.route("/")
def index():
    return render_template("dashboard/index.html", s=attendance.dashboard_stats(), statuses=STATUSES)


@dashboard_bp.route("/records")
def records():
    f = _filters_from(request.args)
    rows = attendance.list_records(**f)
    return render_template(
        "dashboard/records.html",
        records=rows,
        total=len(rows),
        breakdown=attendance.count_by_status(f["search"], f["day"]),
        students=list_students(),
        statuses=STATUSES,
        f=f,
        date_value=f["day"].isoformat() if f["day"] else "",
        now=datetime.now().strftime("%Y-%m-%dT%H:%M"),
        current_url=request.full_path.rstrip("?"),
    )


@dashboard_bp.route("/records/add", methods=["POST"])
def add():
    when = parse_timestamp(request.form.get("timestamp"))
    try:
        rec = attendance.add_attendance(request.form.get("student_id"), request.form.get("status"), when)
        flash(f"Added {rec['status']} for {rec['name']} ({rec['timestamp']}).", "success")
    except DuplicateAttendance as dup:
        r = dup.record
        flash(f"{r['name']} already has a record that day ({r['status']}, {r['timestamp']}). Update it instead.", "warning")
    except StudentNotFound:
        flash("That student is not registered.", "error")
    except (InvalidStudentID, InvalidStatus):
        flash("Choose a valid student and status.", "error")
    return _back()


@dashboard_bp.route("/records/update", methods=["POST"])
def update():
    try:
        attendance.update_status(request.form.get("student_id"), request.form.get("timestamp"),
                                 request.form.get("status"))
        flash("Record updated.", "success")
    except RecordNotFound:
        flash("That record no longer exists.", "error")
    except InvalidStatus:
        flash("Invalid status.", "error")
    return _back()


@dashboard_bp.route("/records/delete", methods=["POST"])
def delete():
    try:
        attendance.delete_record(request.form.get("student_id"), request.form.get("timestamp"))
        flash("Record deleted.", "success")
    except RecordNotFound:
        flash("That record no longer exists.", "error")
    return _back()


@dashboard_bp.route("/records/export")
def export():
    """CSV of the records currently shown (same search / filters / sort)."""
    rows = attendance.list_records(**_filters_from(request.args))
    name = f"attendance_records_{datetime.now():%Y%m%d_%H%M%S}.csv"
    return Response(attendance.export_csv(rows), mimetype="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f"attachment; filename={name}"})
