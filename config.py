import os
from datetime import timedelta

from dotenv import load_dotenv

load_dotenv()


def _csv_env(name: str, default: str = "") -> list[str]:
    return [item.strip() for item in os.getenv(name, default).split(",") if item.strip()]


class Config:
    APP_NAME = os.getenv("APP_NAME", "CostFlow")
    APP_ENV = os.getenv("APP_ENV", "development").lower()
    DEBUG = os.getenv("DEBUG", "false").lower() == "true"

    SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-only-change-me")
    PERMANENT_SESSION_LIFETIME = timedelta(hours=int(os.getenv("SESSION_HOURS", "8")))
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = APP_ENV not in {"development", "local", "dev-local"}

    # Authentication
    # local: development-only identity screen
    # entra: Microsoft Entra ID authorization-code flow via MSAL
    AUTH_MODE = os.getenv("AUTH_MODE", "local").lower()
    AUTH_TENANT_ID = os.getenv("AUTH_TENANT_ID", "")
    AUTH_CLIENT_ID = os.getenv("AUTH_CLIENT_ID", "")
    AUTH_CLIENT_SECRET = os.getenv("AUTH_CLIENT_SECRET", "")
    AUTH_REDIRECT_URI = os.getenv("AUTH_REDIRECT_URI", "")
    AUTH_SCOPES = _csv_env("AUTH_SCOPES", "User.Read")
    AUTH_ALLOWED_DOMAINS = [d.lower() for d in _csv_env("AUTH_ALLOWED_DOMAINS")]
    AUTH_ADMIN_EMAILS = [e.lower() for e in _csv_env("AUTH_ADMIN_EMAILS")]

    # Import module
    MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "14"))
    MAX_CONTENT_LENGTH = MAX_UPLOAD_MB * 1024 * 1024
    IMPORT_ALLOWED_EXTENSIONS = {"csv", "xlsx"}
    IMPORT_REQUIRED_COLUMNS = _csv_env("IMPORT_REQUIRED_COLUMNS")
    IMPORT_BACKEND = os.getenv("IMPORT_BACKEND", "preview").lower()

    # Future Databricks integration placeholders
    DATABRICKS_SERVER_HOSTNAME = os.getenv("DATABRICKS_SERVER_HOSTNAME", "")
    DATABRICKS_HTTP_PATH = os.getenv("DATABRICKS_HTTP_PATH", "")
    DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN", "")
    DATABRICKS_CATALOG = os.getenv("DATABRICKS_CATALOG", "")
    DATABRICKS_SCHEMA = os.getenv("DATABRICKS_SCHEMA", "")
    DATABRICKS_TABLE = os.getenv("DATABRICKS_TABLE", "")

    @classmethod
    def auth_is_configured(cls) -> bool:
        if cls.AUTH_MODE == "local":
            return True
        return all([cls.AUTH_TENANT_ID, cls.AUTH_CLIENT_ID, cls.AUTH_CLIENT_SECRET])
