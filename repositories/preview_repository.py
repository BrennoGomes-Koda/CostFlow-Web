import pandas as pd

from repositories.base import ImportRepository


class PreviewRepository(ImportRepository):
    """Development repository: validates data without persisting it.

    This intentionally keeps the web container stateless, which is compatible
    with MDP. Databricks can replace this implementation later.
    """

    def save(self, dataframe: pd.DataFrame, metadata: dict) -> dict:
        return {
            "persisted": False,
            "backend": "preview",
            "message": "Arquivo validado. Persistência ainda não habilitada.",
        }
