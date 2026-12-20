"""QR generation: view and download each student's QR code (or all of them as a ZIP)."""
import io
import zipfile

from flask import Response, abort, render_template, request, send_file

from core.students import get_student, list_students
from core.validators import is_valid_student_id, normalize_id

from . import qr_bp
from .generator import make_qr_png


def _student_or_404(student_id):
    sid = normalize_id(student_id)
    student = get_student(sid) if is_valid_student_id(sid) else None
    if not student:
        abort(404)
    return student


@qr_bp.route("/")
def index():
    q = request.args.get("search", "").strip()
    return render_template("qr_generation/index.html", students=list_students(q), search=q)


@qr_bp.route("/view/<student_id>")
def view(student_id):
    return render_template("qr_generation/view.html", student=_student_or_404(student_id))


@qr_bp.route("/image/<student_id>.png")
def image(student_id):
    s = _student_or_404(student_id)
    return Response(make_qr_png(s["student_id"]), mimetype="image/png",
                    headers={"Cache-Control": "no-cache"})


@qr_bp.route("/download/<student_id>")
def download(student_id):
    s = _student_or_404(student_id)
    return send_file(io.BytesIO(make_qr_png(s["student_id"])), mimetype="image/png",
                     as_attachment=True, download_name=f"QR_{s['student_id']}.png")


@qr_bp.route("/download-all")
def download_all():
    """ZIP of QR codes for every student (or only those matching ?search=)."""
    students = list_students(request.args.get("search", "").strip())
    if not students:
        abort(404)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for s in students:
            z.writestr(f"QR_{s['student_id']}.png", make_qr_png(s["student_id"]))
    buf.seek(0)
    return send_file(buf, mimetype="application/zip", as_attachment=True, download_name="student_qr_codes.zip")
