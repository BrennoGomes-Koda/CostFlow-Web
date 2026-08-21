from flask import current_app

from repositories.databricks_repository import DatabricksRepository
from repositories.preview_repository import PreviewRepository


def get_import_repository():
    backend = current_app.config["IMPORT_BACKEND"]
    if backend == "preview":
        return PreviewRepository()
    if backend == "databricks":
        return DatabricksRepository(
            {
                "server_hostname": current_app.config["DATABRICKS_SERVER_HOSTNAME"],
                "http_path": current_app.config["DATABRICKS_HTTP_PATH"],
                "token": current_app.config["DATABRICKS_TOKEN"],
                "catalog": current_app.config["DATABRICKS_CATALOG"],
                "schema": current_app.config["DATABRICKS_SCHEMA"],
                "table": current_app.config["DATABRICKS_TABLE"],
            }
        )
    raise RuntimeError(f"IMPORT_BACKEND desconhecido: {backend}")
