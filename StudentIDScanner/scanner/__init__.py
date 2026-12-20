from flask import Blueprint

scanner_bp = Blueprint(
    "scanner", __name__,
    template_folder="templates",
    static_folder="static", static_url_path="/scanner-static",
)

from . import routes  # noqa: E402,F401
