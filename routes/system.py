from flask import Blueprint, current_app, jsonify

system_bp = Blueprint("system", __name__)


@system_bp.get("/health")
def health():
    # Keep this endpoint dependency-free. MDP should be able to verify the web
    # process even if an external dependency such as Databricks is unavailable.
    return jsonify(
        {
            "status": "ok",
            "service": current_app.config["APP_NAME"],
            "environment": current_app.config["APP_ENV"],
        }
    )
