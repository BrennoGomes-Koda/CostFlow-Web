from abc import ABC, abstractmethod

import pandas as pd


class ImportRepository(ABC):
    @abstractmethod
    def save(self, dataframe: pd.DataFrame, metadata: dict) -> dict:
        """Persist an imported DataFrame and return repository metadata."""
        raise NotImplementedError
