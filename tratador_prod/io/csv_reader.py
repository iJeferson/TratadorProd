"""Strategy — tentativas de encoding/separador para CSV brasileiro."""

from __future__ import annotations

from typing import Protocol

import pandas as pd

from tratador_prod.domain.columns import normalizar_nomes_colunas


class CsvReader(Protocol):
    def read(self, caminho: str) -> pd.DataFrame: ...


class CsvRobustReader:
    """Tenta combinações comuns de encoding e separador."""

    ENCODINGS = ("utf-8", "utf-8-sig", "latin-1", "cp1252")
    SEPARATORS = (",", ";", "\t")

    def read(self, caminho: str) -> pd.DataFrame:
        ultimo_erro: Exception | None = None
        for enc in self.ENCODINGS:
            for sep in self.SEPARATORS:
                try:
                    df = pd.read_csv(
                        caminho,
                        encoding=enc,
                        sep=sep,
                        engine="python",
                        on_bad_lines="skip",
                    )
                    if len(df.columns) > 1:
                        return normalizar_nomes_colunas(df)
                except Exception as e:
                    ultimo_erro = e
        if ultimo_erro:
            raise ultimo_erro
        raise ValueError("Não foi possível ler o CSV com os separadores testados.")
