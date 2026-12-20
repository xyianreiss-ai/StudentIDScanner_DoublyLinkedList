import os

import mysql.connector
from dotenv import load_dotenv
from flask import Flask, render_template, url_for

load_dotenv()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-key-change-this")
    app.json.sort_keys = False  # keep record keys in the documented order
    app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024  # photo uploads
    app.config["UPLOAD_FOLDER"] = os.path.join(BASE_DIR, "uploads")
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Each feature lives in its own folder with its own routes/templates/static files.
    from scanner import scanner_bp            # "/"            Web QR scanner (homepage)
    from dashboard import dashboard_bp        # "/dashboard"   statistics + attendance records
    from registration import registration_bp  # "/registration" register students (+ photos)
    from qr_generation import qr_bp           # "/qr"          generate + download QR codes

    for bp in (scanner_bp, dashboard_bp, registration_bp, qr_bp):
        app.register_blueprint(bp)

    @app.template_global()
    def photo_url(filename):
        return url_for("registration.photo", filename=filename) if filename else None

    @app.errorhandler(mysql.connector.Error)
    def database_error(err):
        app.logger.error("Database error: %s", err)
        return render_template(
            "error.html",
            title="Database problem",
            message="Could not talk to MySQL. Make sure MySQL is running and the values in your .env file are correct.",
            detail=str(err),
        ), 503

    @app.errorhandler(404)
    def not_found(_):
        return render_template("error.html", title="Page not found", message="That page does not exist."), 404

    @app.errorhandler(413)
    def too_large(_):
        return render_template("error.html", title="File too large", message="Uploads can be at most 8 MB."), 413

    return app


app = create_app()

if __name__ == "__main__":
    from core.db import init_db

    try:
        init_db()  # creates the database and tables on first run
    except mysql.connector.Error as err:
        print("\n[!] Could not connect to MySQL:", err)
        print("    Check that MySQL is running and DB_USER / DB_PASSWORD in .env are correct.\n")
        raise SystemExit(1)
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)
