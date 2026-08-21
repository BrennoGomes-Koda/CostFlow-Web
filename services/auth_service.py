from flask import current_app, session, url_for


class AuthConfigurationError(RuntimeError):
    pass


class AuthService:
    @staticmethod
    def mode() -> str:
        return current_app.config["AUTH_MODE"]

    @staticmethod
    def redirect_uri() -> str:
        configured = current_app.config.get("AUTH_REDIRECT_URI")
        return configured or url_for("auth.callback", _external=True, _scheme="https")

    @staticmethod
    def _client():
        try:
            import msal
        except ImportError as exc:
            raise AuthConfigurationError(
                "A biblioteca 'msal' não está instalada. Execute pip install -r requirements.txt."
            ) from exc

        tenant = current_app.config["AUTH_TENANT_ID"]
        client_id = current_app.config["AUTH_CLIENT_ID"]
        secret = current_app.config["AUTH_CLIENT_SECRET"]
        if not all([tenant, client_id, secret]):
            raise AuthConfigurationError(
                "AUTH_TENANT_ID, AUTH_CLIENT_ID e AUTH_CLIENT_SECRET precisam estar configurados."
            )

        return msal.ConfidentialClientApplication(
            client_id=client_id,
            authority=f"https://login.microsoftonline.com/{tenant}",
            client_credential=secret,
        )

    @classmethod
    def start_entra_flow(cls) -> str:
        client = cls._client()
        flow = client.initiate_auth_code_flow(
            scopes=current_app.config["AUTH_SCOPES"],
            redirect_uri=cls.redirect_uri(),
        )
        if "auth_uri" not in flow:
            raise AuthConfigurationError(f"Não foi possível iniciar autenticação: {flow}")
        session["auth_flow"] = flow
        return flow["auth_uri"]

    @classmethod
    def complete_entra_flow(cls, query_args) -> dict:
        flow = session.get("auth_flow") or {}
        if not flow:
            raise AuthConfigurationError("Fluxo de autenticação expirou. Inicie o login novamente.")

        result = cls._client().acquire_token_by_auth_code_flow(flow, query_args)
        session.pop("auth_flow", None)

        if "error" in result:
            description = result.get("error_description", result["error"])
            raise AuthConfigurationError(description)

        claims = result.get("id_token_claims") or {}
        if not claims:
            raise AuthConfigurationError("O Microsoft Entra ID não retornou identidade do usuário.")
        return claims
