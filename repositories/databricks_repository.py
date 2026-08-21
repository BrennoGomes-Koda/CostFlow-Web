import pandas as pd

from repositories.base import ImportRepository


class DatabricksRepository(ImportRepository):
    """Future Databricks adapter.

    The UI/import service should not need changes when Databricks is enabled.
    Only this adapter will implement authentication, table target, merge/append
    strategy and transaction/audit metadata.
    """

    def __init__(self, config: dict):
        self.config = config

    def save(self, dataframe: pd.DataFrame, metadata: dict) -> dict:
        raise RuntimeError(
            "IMPORT_BACKEND=databricks foi selecionado, mas o adapter ainda não foi habilitado. "
            "Configure a conexão e implemente a estratégia de escrita antes de usar em produção."
        )
