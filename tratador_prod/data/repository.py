"""Repository Pattern — armazena DataFrame processado para o dashboard."""

from __future__ import annotations

from typing import Protocol

import pandas as pd


class DataFrameRepository(Protocol):
    def get(self) -> pd.DataFrame | None: ...
    def set(self, df: pd.DataFrame | None) -> None: ...
    def has_data(self) -> bool: ...


class InMemoryDashboardRepository:
    def __init__(self) -> None:
        self._df: pd.DataFrame | None = None

    def get(self) -> pd.DataFrame | None:
        return self._df

    def set(self, df: pd.DataFrame | None) -> None:
        self._df = df

    def has_data(self) -> bool:
        return self._df is not None and not self._df.empty
