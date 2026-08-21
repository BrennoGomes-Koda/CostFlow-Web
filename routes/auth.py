from functools import wraps

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from services.auth_service import AuthConfigurationError, AuthService
from services.authorization_service import AuthorizationService
from services.csrf_service import csrf_protect

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user"):
            return redirect(url_for("auth.login", next=request.full_path.rstrip("?")))
        return view(*args, **kwargs)

    return wrapped


@auth_bp.get("/login")
def login():
    if session.get("user"):
        return redirect(url_for("main.home"))

    if current_app.config["AUTH_MODE"] == "entra":
        try:
            return redirect(AuthService.start_entra_flow())
        except AuthConfigurationError as exc:
            return render_template("auth/login.html", auth_error=str(exc), mode="entra"), 500

    return render_template("auth/login.html", auth_error=None, mode="local")


@auth_bp.post("/local")
@csrf_protect
def local_login():
    if current_app.config["AUTH_MODE"] != "local":
        return redirect(url_for("auth.login"))

    name = request.form.get("name", "").strip() or "CostFlow Developer"
    email = request.form.get("email", "").strip().lower() or "developer@local"

    session.clear()
    session.permanent = True
    session["user"] = {
        "name": name,
        "email": email,
        "oid": "local-development-user",
        "roles": ["user", "developer"],
        "auth_source": "local",
    }
    flash("Sessão local iniciada. Este modo é apenas para desenvolvimento.", "info")
    return redirect(url_for("main.home"))


@auth_bp.get("/callback")
def callback():
    if current_app.config["AUTH_MODE"] != "entra":
        return redirect(url_for("auth.login"))

    try:
        claims = AuthService.complete_entra_flow(request.args)
        decision = AuthorizationService.evaluate(claims)
        if not decision.allowed:
            session.clear()
            return render_template("auth/login.html", auth_error=decision.reason, mode="entra"), 403

        email = (
            claims.get("preferred_username")
            or claims.get("email")
            or claims.get("upn")
            or ""
        )
        session.clear()
        session.permanent = True
        session["user"] = {
            "name": claims.get("name") or email or "Usuário CostFlow",
            "email": email,
            "oid": claims.get("oid", ""),
            "roles": decision.roles,
            "auth_source": "entra",
        }
        return redirect(url_for("main.home"))
    except (AuthConfigurationError, ValueError) as exc:
        session.clear()
        return render_template("auth/login.html", auth_error=str(exc), mode="entra"), 400


@auth_bp.post("/logout")
@login_required
@csrf_protect
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
