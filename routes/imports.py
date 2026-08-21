from flask import Blueprint, current_app, flash, render_template, request, session

from repositories import get_import_repository
from routes.auth import login_required
from services.csrf_service import csrf_protect
from services.import_service import ImportService, ImportValidationError

imports_bp = Blueprint("imports", __name__, url_prefix="/imports")


def _service() -> ImportService:
    return ImportService(
        repository=get_import_repository(),
        allowed_extensions=current_app.config["IMPORT_ALLOWED_EXTENSIONS"],
        required_columns=current_app.config["IMPORT_REQUIRED_COLUMNS"],
    )


@imports_bp.get("")
@login_required
def index():
    return render_template("imports/index.html", result=None)


@imports_bp.post("/upload")
@login_required
@csrf_protect
def upload():
    try:
        result = _service().process(request.files.get("file"), user=session.get("user"))
        if result.missing_required_columns:
            flash(
                "Arquivo lido, mas existem colunas obrigatórias ausentes. Revise antes da integração definitiva.",
                "warning",
            )
        else:
            flash("Arquivo validado com sucesso.", "success")
        return render_template("imports/index.html", result=result)
    except ImportValidationError as exc:
        flash(str(exc), "error")
        return render_template("imports/index.html", result=None), 400
