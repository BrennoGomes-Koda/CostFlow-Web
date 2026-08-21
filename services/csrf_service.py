import hmac
import secrets
from functools import wraps

from flask import abort, request, session


def generate_csrf_token() -> str:
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


def validate_csrf() -> bool:
    expected = session.get("_csrf_token", "")
    received = request.form.get("csrf_token", "") or request.headers.get("X-CSRF-Token", "")
    return bool(expected and received and hmac.compare_digest(expected, received))


def csrf_protect(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not validate_csrf():
            abort(400, description="CSRF token inválido ou ausente.")
        return view(*args, **kwargs)

    return wrapped
