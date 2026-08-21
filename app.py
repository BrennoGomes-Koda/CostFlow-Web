import os
from flask import Flask, jsonify, render_template

from routes.imports import imports_bp


def create_app():
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.getenv("SECRET_KEY", "costflow-dev-secret-change-me"),
        MAX_CONTENT_LENGTH=15 * 1024 * 1024,
        UPLOAD_FOLDER=os.getenv("UPLOAD_FOLDER", "/tmp/costflow_uploads"),
    )

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    app.register_blueprint(imports_bp)

    @app.route("/")
    def home():
        recent_notes = [
            {"invoice": "548921", "terminal": "Itapoá", "amount": "R$ 18.450,00", "stage": "Delegação", "due": "22/08/2026"},
            {"invoice": "548922", "terminal": "DP World", "amount": "R$ 42.100,00", "stage": "Aprovação", "due": "25/08/2026"},
            {"invoice": "548923", "terminal": "Portonave", "amount": "R$ 9.870,00", "stage": "Emitir OS", "due": "28/08/2026"},
        ]
        return render_template("home.html", active_page="home", recent_notes=recent_notes)

    @app.route("/health")
    def health():
        return jsonify(status="ok", service="cecostflow-web"), 200

    @app.errorhandler(413)
    def file_too_large(_error):
        return render_template(
            "errors/413.html",
            active_page="importacoes",
            max_size_mb=15,
        ), 413

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
