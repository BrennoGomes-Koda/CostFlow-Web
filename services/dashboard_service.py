class DashboardService:
    """Home data facade.

    The UI already talks only to this service, so the temporary zero-state can
    later be replaced by Databricks queries without changing the home route.
    """

    @staticmethod
    def get_dashboard() -> dict:
        return {
            "stats": [
                {"label": "Notas ativas", "value": 0, "helper": "Base ainda não conectada"},
                {"label": "Aguardando delegação", "value": 0, "helper": "Sem dados carregados"},
                {"label": "Aguardando aprovação", "value": 0, "helper": "Sem dados carregados"},
                {"label": "Próximas do vencimento", "value": 0, "helper": "Sem dados carregados"},
            ],
            "stages": [
                {"label": "Delegação", "value": 0},
                {"label": "Emitir OS NPC/EC", "value": 0},
                {"label": "Aprovação", "value": 0},
                {"label": "A enviar", "value": 0},
                {"label": "Enviado", "value": 0},
                {"label": "Finalizadas", "value": 0},
            ],
            "data_connected": False,
        }
