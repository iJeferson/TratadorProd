"""Facade do pipeline — aplica cadeia de transformadores."""

from __future__ import annotations

import pandas as pd

from tratador_prod.processing.transformers import (
    DEFAULT_TRANSFORMERS,
    DataFrameTransformer,
)


class DataFramePipeline:
    def __init__(self, transformers: tuple[DataFrameTransformer, ...] | None = None) -> None:
        self._transformers = transformers or DEFAULT_TRANSFORMERS

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        for transformer in self._transformers:
            df = transformer.transform(df)
        return df
