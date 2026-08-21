from dataclasses import dataclass

from flask import current_app


@dataclass(frozen=True)
class AuthorizationDecision:
    allowed: bool
    roles: list[str]
    reason: str = ""


class AuthorizationService:
    """Small authorization layer prepared for Entra-group based roles later.

    Today it supports optional allowed e-mail domains and an admin e-mail list.
    Later this class can map Entra group IDs / Databricks roles without changing
    route code or templates.
    """

    @staticmethod
    def evaluate(claims: dict) -> AuthorizationDecision:
        email = (
            claims.get("preferred_username")
            or claims.get("email")
            or claims.get("upn")
            or ""
        ).lower()

        allowed_domains = current_app.config["AUTH_ALLOWED_DOMAINS"]
        if allowed_domains and "@" in email:
            domain = email.rsplit("@", 1)[1]
            if domain not in allowed_domains:
                return AuthorizationDecision(False, [], "Domínio não autorizado para o CostFlow.")

        roles = ["user"]
        if email and email in current_app.config["AUTH_ADMIN_EMAILS"]:
            roles.append("admin")

        return AuthorizationDecision(True, roles)
