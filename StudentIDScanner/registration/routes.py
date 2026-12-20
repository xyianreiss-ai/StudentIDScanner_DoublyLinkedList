"""Student registration: add student info (+ photo), list/search students, live duplicate-ID check."""
from flask import (current_app, flash, jsonify, redirect, render_template, request,
                   send_from_directory, url_for)

from core import students
from core.validators import clean_text, is_valid_student_id, normalize_id

from . import registration_bp
from .photos import PhotoError, delete_photo, save_photo


@registration_bp.route("/")
def index():
    q = request.args.get("search", "").strip()
    return render_template("registration/students.html", students=students.list_students(q), search=q)


@registration_bp.route("/new", methods=["GET", "POST"])
def new():
    form = {"student_id": "", "name": "", "section": ""}
    if request.method == "POST":
        form = {
            "student_id": normalize_id(request.form.get("student_id")),
            "name": clean_text(request.form.get("name"), 150),
            "section": clean_text(request.form.get("section"), 50),
        }
        error = None
        if not is_valid_student_id(form["student_id"]):
            error = "ID must look like YYYY-NNNNN-BR-N, e.g. 2025-00123-MN-0."
        elif not form["name"] or not form["section"]:
            error = "Full name and section are required."
        elif students.student_exists(form["student_id"]):
            error = f"{form['student_id']} is already registered."

        filename = None
        photo = request.files.get("photo")
        if not error and photo and photo.filename:
            try:
                filename = save_photo(photo, current_app.config["UPLOAD_FOLDER"])
            except PhotoError as e:
                error = str(e)

        if not error:
            try:
                students.add_student(form["student_id"], form["name"], form["section"], filename)
            except students.DuplicateStudent:
                delete_photo(filename, current_app.config["UPLOAD_FOLDER"])
                error = f"{form['student_id']} is already registered."
            except Exception:
                delete_photo(filename, current_app.config["UPLOAD_FOLDER"])
                raise
            else:
                flash(f"{form['name']} registered. Their QR code is ready below.", "success")
                return redirect(url_for("qr.view", student_id=form["student_id"]))
        flash(error, "error")
    return render_template("registration/form.html", form=form)


@registration_bp.route("/check-id")
def check_id():
    """Check Duplicate ID - used by the form while typing."""
    sid = normalize_id(request.args.get("student_id"))
    if not is_valid_student_id(sid):
        return jsonify(valid=False, exists=False)
    return jsonify(valid=True, exists=students.student_exists(sid))


@registration_bp.route("/photo/<path:filename>")
def photo(filename):
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], filename)
