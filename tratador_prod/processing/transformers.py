"""Chain of Responsibility — cada transformador com uma responsabilidade (SRP)."""

from __future__ import annotations

from typing import Protocol

import pandas as pd

from tratador_prod.domain.columns import (
    garantir_coluna_operador,
    normalizar_nomes_colunas,
    sanitizar_coluna_erro_rfb,
)


class DataFrameTransformer(Protocol):
    def transform(self, df: pd.DataFrame) -> pd.DataFrame: ...


class NormalizeColumnsTransformer:
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        df = normalizar_nomes_colunas(df)
        return garantir_coluna_operador(df)


class TextColumnsTransformer:
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        obj_cols = pd.Index([])
        for inc in (["object", "string", "str"], ["object", "string"], ["object"]):
            try:
                obj_cols = df.select_dtypes(include=inc).columns
                break
            except (TypeError, ValueError):
                continue
        for c in obj_cols:
            if c == "ERRO_RFB":
                continue
            df[c] = df[c].astype(str).str.strip()
            df[c] = df[c].replace({"nan": "", "None": ""})
        return df


class ProtocolCpfTransformer:
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        if "PROTOCOLO" in df.columns:
            df["PROTOCOLO"] = df["PROTOCOLO"].astype(str)
        if "CPF" in df.columns:
            df["CPF"] = df["CPF"].apply(
                lambda x: str(x).split(".")[0]
                if pd.notna(x) and str(x) not in ("", "nan")
                else ""
            )
        return df


class DateColumnsTransformer:
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        if "DATA_NASCIMENTO" in df.columns:
            df["DATA_NASCIMENTO"] = pd.to_datetime(df["DATA_NASCIMENTO"], errors="coerce")
            df["DATA_NASCIMENTO_STR"] = df["DATA_NASCIMENTO"].dt.strftime("%Y-%m-%d")
        if "DT_ATENDIMENTO" in df.columns:
            df["DT_ATENDIMENTO"] = pd.to_datetime(df["DT_ATENDIMENTO"], errors="coerce")
        if "FIM_ATENDIMENTO" in df.columns:
            df["FIM_ATENDIMENTO"] = pd.to_datetime(df["FIM_ATENDIMENTO"], errors="coerce")
        return df


class TempoAtendimentoTransformer:
    @staticmethod
    def _formatar_tempo(td) -> str:
        if pd.isna(td):
            return ""
        total_segundos = int(td.total_seconds())
        if total_segundos < 0:
            return ""
        horas = total_segundos // 3600
        minutos = (total_segundos % 3600) // 60
        segundos = total_segundos % 60
        if horas > 0:
            return f"{horas:02d}:{minutos:02d}:{segundos:02d}"
        return f"{minutos:02d}:{segundos:02d}"

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        if "DT_ATENDIMENTO" in df.columns and "FIM_ATENDIMENTO" in df.columns:
            delta = df["FIM_ATENDIMENTO"] - df["DT_ATENDIMENTO"]
            df["TEMPO_HORAS"] = delta.apply(self._formatar_tempo)
            if "TEMPO_ATENDIMENTO_MIN" not in df.columns:
                df["TEMPO_ATENDIMENTO_MIN"] = (delta.dt.total_seconds() / 60.0).round().astype(
                    "Int64"
                )
        return df


class CarteiraTransformer:
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        if "CARTEIRA_IMPRES" in df.columns:
            df["CARTEIRA_IMPRES"] = (
                df["CARTEIRA_IMPRES"].astype(str).str.upper().str.strip()
            )
        return df


class ErroRfbTransformer:
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        if "ERRO_RFB" in df.columns:
            df["ERRO_RFB"] = sanitizar_coluna_erro_rfb(df["ERRO_RFB"])
        return df


class IdadeAtendimentoTransformer:
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        if "DATA_NASCIMENTO" in df.columns and "DT_ATENDIMENTO" in df.columns:
            na = df["DATA_NASCIMENTO"]
            at = df["DT_ATENDIMENTO"]
            ok = na.notna() & at.notna()
            bday = (at.dt.month > na.dt.month) | (
                (at.dt.month == na.dt.month) & (at.dt.day >= na.dt.day)
            )
            anos = at.dt.year - na.dt.year - (~bday).astype(int)
            anos = anos.where(ok)
            df["IDADE_ATENDIMENTO"] = anos.where((anos >= 0) & (anos <= 120)).astype("Int64")
        return df


DEFAULT_TRANSFORMERS: tuple[DataFrameTransformer, ...] = (
    NormalizeColumnsTransformer(),
    TextColumnsTransformer(),
    ProtocolCpfTransformer(),
    DateColumnsTransformer(),
    TempoAtendimentoTransformer(),
    CarteiraTransformer(),
    ErroRfbTransformer(),
    IdadeAtendimentoTransformer(),
)
