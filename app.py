import logging
import os
import time
from logging.config import dictConfig

from flask import Flask, g, jsonify, request, session
from werkzeug.middleware.proxy_fix import ProxyFix

from config import Config
from routes import register_blueprints
from services.csrf_service import generate_csrf_token


def configure_logging() -> None:
    level = os.getenv("LOG_LEVEL", "INFO").upper()
    dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "default": {
                    "format": "%(asctime)s %(levelname)s %(name)s %(message)s",
                }
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "default",
                }
            },
            "root": {"level": level, "handlers": ["console"]},
        }
    )


def create_app() -> Flask:
    configure_logging()

    app = Flask(__name__)
    app.config.from_object(Config)
    validate_runtime_config(app)

    # MDP/HTTP Proxy terminates HTTPS before forwarding traffic to the container.
    # ProxyFix makes Flask generate correct external HTTPS URLs for auth callbacks.
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_port=1)

    register_blueprints(app)
    register_context(app)
    register_observability(app)
    register_security_headers(app)
    register_error_handlers(app)

    return app


def validate_runtime_config(app: Flask) -> None:
    env = app.config["APP_ENV"]
    is_prod = env in {"prod", "production"}

    if is_prod and app.config["SECRET_KEY"] == "dev-only-change-me":
        raise RuntimeError("FLASK_SECRET_KEY precisa vir do MSS em produção.")

    if is_prod and app.config["AUTH_MODE"] != "entra":
        raise RuntimeError("AUTH_MODE=entra é obrigatório para esta base do CostFlow em produção.")

    if app.config["AUTH_MODE"] == "entra" and not Config.auth_is_configured():
        raise RuntimeError(
            "Autenticação Entra selecionada, mas AUTH_TENANT_ID, AUTH_CLIENT_ID ou "
            "AUTH_CLIENT_SECRET não foram configurados."
        )


def register_context(app: Flask) -> None:
    @app.context_processor
    def inject_context():
        return {
            "current_user": session.get("user"),
            "csrf_token": generate_csrf_token,
            "app_name": app.config["APP_NAME"],
            "app_env": app.config["APP_ENV"],
        }


def register_observability(app: Flask) -> None:
    logger = logging.getLogger("costflow.http")

    @app.before_request
    def start_request_timer():
        g.request_started_at = time.perf_counter()

    @app.after_request
    def log_request(response):
        if request.path != "/health":
            started = getattr(g, "request_started_at", time.perf_counter())
            duration_ms = round((time.perf_counter() - started) * 1000, 2)
            user = session.get("user") or {}
            logger.info(
                "http_request method=%s path=%s status=%s duration_ms=%s user=%s",
                request.method,
                request.path,
                response.status_code,
                duration_ms,
                user.get("email", "anonymous"),
            )
        return response


def register_security_headers(app: Flask) -> None:
    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault(
            "Permissions-Policy", "camera=(), microphone=(), geolocation=()"
        )
        return response


def register_error_handlers(app: Flask) -> None:
    from flask import render_template

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(413)
    def payload_too_large(_error):
        max_mb = app.config["MAX_UPLOAD_MB"]
        return (
            render_template(
                "errors/413.html",
                message=f"O arquivo excede o limite configurado de {max_mb} MB.",
            ),
            413,
        )

    @app.errorhandler(500)
    def internal_error(error):
        app.logger.exception("Unhandled application error: %s", error)
        return render_template("errors/500.html"), 500


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8080")), debug=Config.DEBUG)
