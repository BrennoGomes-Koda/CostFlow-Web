from __future__ import annotations

from dataclasses import asdict, dataclass
from io import BytesIO
from pathlib import Path
from typing import Any

import pandas as pd


class ImportValidationError(ValueError):
    pass


@dataclass
class ImportResult:
    filename: str
    rows: int
    columns: int
    duplicate_rows: int
    blank_cells: int
    missing_required_columns: list[str]
    column_names: list[str]
    preview: list[dict[str, Any]]
    repository: dict[str, Any]

    def to_dict(self) -> dict:
        return asdict(self)


class ImportService:
    def __init__(self, repository, allowed_extensions: set[str], required_columns: list[str]):
        self.repository = repository
        self.allowed_extensions = allowed_extensions
        self.required_columns = required_columns

    def process(self, file_storage, user: dict | None = None) -> ImportResult:
        if not file_storage or not file_storage.filename:
            raise ImportValidationError("Selecione um arquivo para importar.")

        filename = Path(file_storage.filename).name
        extension = Path(filename).suffix.lower().lstrip(".")
        if extension not in self.allowed_extensions:
            allowed = ", ".join(sorted(self.allowed_extensions))
            raise ImportValidationError(f"Formato não suportado. Use: {allowed}.")

        raw = file_storage.read()
        if not raw:
            raise ImportValidationError("O arquivo enviado está vazio.")

        dataframe = self._read(raw, extension)
        dataframe = self._clean(dataframe)

        if dataframe.empty and len(dataframe.columns) == 0:
            raise ImportValidationError("Não foi possível identificar dados no arquivo.")

        columns = [str(col).strip() for col in dataframe.columns]
        dataframe.columns = columns

        missing = [col for col in self.required_columns if col not in columns]
        duplicate_rows = int(dataframe.duplicated().sum()) if not dataframe.empty else 0
        blank_cells = int(dataframe.isna().sum().sum()) if not dataframe.empty else 0

        metadata = {
            "filename": filename,
            "rows": int(len(dataframe)),
            "columns": int(len(dataframe.columns)),
            "uploaded_by": (user or {}).get("email", "unknown"),
        }
        repository_result = self.repository.save(dataframe, metadata)

        preview_df = dataframe.head(12).copy()
        preview_df = preview_df.where(pd.notna(preview_df), "")
        preview = [
            {str(key): self._display_value(value) for key, value in row.items()}
            for row in preview_df.to_dict(orient="records")
        ]

        return ImportResult(
            filename=filename,
            rows=int(len(dataframe)),
            columns=int(len(dataframe.columns)),
            duplicate_rows=duplicate_rows,
            blank_cells=blank_cells,
            missing_required_columns=missing,
            column_names=columns,
            preview=preview,
            repository=repository_result,
        )

    @staticmethod
    def _clean(dataframe: pd.DataFrame) -> pd.DataFrame:
        dataframe = dataframe.copy()
        dataframe.columns = [str(c).strip() for c in dataframe.columns]
        dataframe = dataframe.dropna(axis=0, how="all").dropna(axis=1, how="all")
        return dataframe.reset_index(drop=True)

    @staticmethod
    def _read(raw: bytes, extension: str) -> pd.DataFrame:
        if extension == "xlsx":
            try:
                return pd.read_excel(BytesIO(raw), engine="openpyxl")
            except Exception as exc:
                raise ImportValidationError(f"Não foi possível ler o Excel: {exc}") from exc

        if extension == "csv":
            errors: list[str] = []
            for encoding in ("utf-8-sig", "utf-8", "latin-1"):
                try:
                    # sep=None lets pandas infer comma/semicolon/tab-delimited reports.
                    return pd.read_csv(
                        BytesIO(raw),
                        encoding=encoding,
                        sep=None,
                        engine="python",
                    )
                except Exception as exc:
                    errors.append(f"{encoding}: {exc}")
            raise ImportValidationError(
                "Não foi possível ler o CSV. Tentativas de encoding falharam: " + " | ".join(errors)
            )

        raise ImportValidationError("Extensão de arquivo inválida.")

    @staticmethod
    def _display_value(value: Any) -> str:
        if value is None or value == "":
            return ""
        if isinstance(value, pd.Timestamp):
            return value.strftime("%d/%m/%Y %H:%M") if value.hour or value.minute else value.strftime("%d/%m/%Y")
        text = str(value)
        return text[:500]
