from flask import Blueprint

registration_bp = Blueprint(
    "registration", __name__,
    url_prefix="/registration",
    template_folder="templates",
    static_folder="static", static_url_path="/static",
)

from . import routes  # noqa: E402,F401
