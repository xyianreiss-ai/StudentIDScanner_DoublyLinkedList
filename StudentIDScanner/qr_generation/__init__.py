from flask import Blueprint

qr_bp = Blueprint(
    "qr", __name__,
    url_prefix="/qr",
    template_folder="templates",
)

from . import routes  # noqa: E402,F401
