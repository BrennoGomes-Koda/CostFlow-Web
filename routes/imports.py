from datetime import datetime

from flask import Blueprint, current_app, redirect, render_template, request, session, url_for

from services.import_service import (
    IMPORT_HISTORY,
    get_import_summary,
    prepare_upload,
)

imports_bp = Blueprint("imports", __name__, url_prefix="/importacoes")


@imports_bp.get("/")
def index():
    summary = get_import_summary()
    return render_template(
        "imports/index.html",
        active_page="importacoes",
        summary=summary,
        imports=IMPORT_HISTORY,
    )


@imports_bp.get("/nova")
def new_import():
    return render_template(
        "imports/new.html",
        active_page="importacoes",
    )


@imports_bp.post("/preparar")
def prepare():
    uploaded_file = request.files.get("arquivo")
    metadata = {
        "terminal": request.form.get("terminal", "").strip(),
        "competencia": request.form.get("competencia", "").strip(),
        "origem": request.form.get("origem", "").strip(),
        "observacao": request.form.get("observacao", "").strip(),
    }

    result = prepare_upload(
        uploaded_file=uploaded_file,
        metadata=metadata,
        upload_folder=current_app.config["UPLOAD_FOLDER"],
    )

    if not result["ok"]:
        return render_template(
            "imports/new.html",
            active_page="importacoes",
            error=result["error"],
            form=metadata,
        ), 400

    session["pending_import"] = result["payload"]
    return redirect(url_for("imports.review"))


@imports_bp.get("/revisao")
def review():
    pending = session.get("pending_import")
    if not pending:
        return redirect(url_for("imports.new_import"))

    return render_template(
        "imports/review.html",
        active_page="importacoes",
        item=pending,
    )


@imports_bp.post("/confirmar")
def confirm():
    pending = session.get("pending_import")
    if not pending:
        return redirect(url_for("imports.new_import"))

    pending["status"] = "Pronto para processar"
    pending["import_id"] = datetime.now().strftime("IMP-%Y-%m%d-%H%M%S")
    session["last_import"] = pending
    session.pop("pending_import", None)

    return redirect(url_for("imports.success"))


@imports_bp.get("/concluida")
def success():
    item = session.get("last_import")
    if not item:
        return redirect(url_for("imports.index"))

    return render_template(
        "imports/success.html",
        active_page="importacoes",
        item=item,
    )


@imports_bp.get("/<import_id>")
def detail(import_id):
    item = next((row for row in IMPORT_HISTORY if row["id"] == import_id), None)
    if item is None:
        item = {
            "id": import_id,
            "file": "Relatorio_de_Containeres-Itapoa.xlsx",
            "terminal": "Itapoá",
            "date": "21/08/2026 08:32",
            "records": 482,
            "valid": 474,
            "warnings": 6,
            "errors": 2,
            "status": "Com pendências",
            "owner": "Importação manual",
        }

    return render_template(
        "imports/detail.html",
        active_page="importacoes",
        item=item,
    )
