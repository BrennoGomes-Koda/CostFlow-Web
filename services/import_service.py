import csv
import os
import uuid
from pathlib import Path

from openpyxl import load_workbook
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {".xlsx", ".csv"}

IMPORT_HISTORY = [
    {
        "id": "IMP-2026-0821-0041",
        "file": "Relatorio_de_Containeres-Itapoa.xlsx",
        "terminal": "Itapoá",
        "date": "21/08/2026 08:10",
        "records": 482,
        "valid": 474,
        "warnings": 6,
        "errors": 2,
        "status": "Com pendências",
        "owner": "Importação manual",
    },
    {
        "id": "IMP-2026-0820-0039",
        "file": "Custos_DPW_20082026.xlsx",
        "terminal": "DP World",
        "date": "20/08/2026 15:44",
        "records": 718,
        "valid": 718,
        "warnings": 0,
        "errors": 0,
        "status": "Concluído",
        "owner": "Importação manual",
    },
    {
        "id": "IMP-2026-0820-0038",
        "file": "Portonave_Agosto.csv",
        "terminal": "Portonave",
        "date": "20/08/2026 11:18",
        "records": 356,
        "valid": 349,
        "warnings": 7,
        "errors": 0,
        "status": "Concluído",
        "owner": "Importação manual",
    },
]


def get_import_summary():
    return {
        "today": 4,
        "records": 1556,
        "pending": 1,
        "errors": 2,
    }


def prepare_upload(uploaded_file, metadata, upload_folder):
    validation_error = _validate_request(uploaded_file, metadata)
    if validation_error:
        return {"ok": False, "error": validation_error}

    filename = secure_filename(uploaded_file.filename)
    extension = Path(filename).suffix.lower()
    upload_id = str(uuid.uuid4())
    stored_name = f"{upload_id}{extension}"
    stored_path = os.path.join(upload_folder, stored_name)
    uploaded_file.save(stored_path)

    try:
        preview = _read_preview(stored_path, extension)
    except Exception as exc:
        try:
            os.remove(stored_path)
        except OSError:
            pass
        return {"ok": False, "error": f"Não foi possível ler o arquivo: {exc}"}

    payload = {
        "upload_id": upload_id,
        "filename": filename,
        "extension": extension.replace(".", "").upper(),
        "size": _format_size(os.path.getsize(stored_path)),
        "terminal": metadata["terminal"],
        "competencia": metadata["competencia"],
        "origem": metadata["origem"],
        "observacao": metadata["observacao"],
        "columns": preview["columns"],
        "rows": preview["rows"],
        "total_rows": preview["total_rows"],
        "validation": _build_demo_validation(preview),
    }

    return {"ok": True, "payload": payload}


def _validate_request(uploaded_file, metadata):
    if uploaded_file is None or uploaded_file.filename == "":
        return "Selecione um arquivo para continuar."

    extension = Path(uploaded_file.filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        return "Formato não suportado. Use arquivos XLSX ou CSV."

    if not metadata.get("terminal"):
        return "Informe o terminal responsável pelo arquivo."

    if not metadata.get("competencia"):
        return "Informe a competência da importação."

    if not metadata.get("origem"):
        return "Informe a origem dos dados."

    return None


def _read_preview(path, extension):
    if extension == ".xlsx":
        return _read_xlsx(path)
    return _read_csv(path)


def _read_xlsx(path):
    workbook = load_workbook(path, read_only=True, data_only=True)
    sheet = workbook.active
    iterator = sheet.iter_rows(values_only=True)

    first_row = next(iterator, None)
    if first_row is None:
        raise ValueError("o arquivo está vazio")

    columns = [_normalize_header(value, index) for index, value in enumerate(first_row, start=1)]
    rows = []
    total_rows = 0

    for row in iterator:
        if not any(value is not None and str(value).strip() for value in row):
            continue
        total_rows += 1
        if len(rows) < 6:
            values = list(row[: len(columns)]) + [None] * max(0, len(columns) - len(row))
            rows.append([_display_value(value) for value in values[: len(columns)]])

    workbook.close()
    return {"columns": columns, "rows": rows, "total_rows": total_rows}


def _read_csv(path):
    with open(path, "r", encoding="utf-8-sig", newline="", errors="replace") as handle:
        sample = handle.read(4096)
        handle.seek(0)

        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        except csv.Error:
            dialect = csv.excel

        reader = csv.reader(handle, dialect)
        first_row = next(reader, None)
        if first_row is None:
            raise ValueError("o arquivo está vazio")

        columns = [_normalize_header(value, index) for index, value in enumerate(first_row, start=1)]
        rows = []
        total_rows = 0

        for row in reader:
            if not any(str(value).strip() for value in row):
                continue
            total_rows += 1
            if len(rows) < 6:
                values = list(row[: len(columns)]) + [None] * max(0, len(columns) - len(row))
            rows.append([_display_value(value) for value in values[: len(columns)]])

    return {"columns": columns, "rows": rows, "total_rows": total_rows}


def _build_demo_validation(preview):
    columns_lower = {column.lower() for column in preview["columns"]}
    expected = ["booking", "container", "terminal", "cost type", "amount"]
    matched = [field for field in expected if field in columns_lower]

    return {
        "recognized_columns": len(preview["columns"]),
        "expected_matches": len(matched),
        "warnings": 0 if preview["total_rows"] else 1,
        "errors": 0,
    }


def _normalize_header(value, index):
    text = "" if value is None else str(value).strip()
    return text or f"Coluna {index}"


def _display_value(value):
    if value is None:
        return "—"
    text = str(value)
    return text[:80] + ("…" if len(text) > 80 else "")


def _format_size(size_bytes):
    if size_bytes < 1024:
        return f"{size_bytes} B"
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    return f"{size_bytes / (1024 * 1024):.1f} MB"
