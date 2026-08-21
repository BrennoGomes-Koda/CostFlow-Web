from flask import Flask


def register_blueprints(app: Flask) -> None:
    from routes.auth import auth_bp
    from routes.imports import imports_bp
    from routes.main import main_bp
    from routes.system import system_bp

    app.register_blueprint(system_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(imports_bp)
