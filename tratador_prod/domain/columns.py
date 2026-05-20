"""Detecção e normalização de colunas."""

from __future__ import annotations

import pandas as pd

from tratador_prod.config import RENOMEAR_COLUNAS


def normalizar_nomes_colunas(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    ren = {k: v for k, v in RENOMEAR_COLUNAS.items() if k in df.columns}
    if ren:
        df = df.rename(columns=ren)
    return df


def garantir_coluna_operador(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty or "OPERADOR" in df.columns:
        return df
    candidatos_exatos = {
        "COLABORADOR",
        "COLABORADOR_NOME",
        "NOME_COLABORADOR",
        "USUARIO",
        "USUÁRIO",
        "LOGIN",
        "MATRICULA",
        "MATRÍCULA",
        "USR_ATENDIMENTO",
        "USUARIO_ATEND",
    }
    for c in df.columns:
        cu = str(c).strip().upper().replace(" ", "_")
        if cu in candidatos_exatos or "COLABOR" in cu:
            return df.rename(columns={c: "OPERADOR"})
    return df


def coluna_carteira(df: pd.DataFrame) -> str | None:
    if df is None or df.empty:
        return None
    for nome in (
        "CARTEIRA_IMPRES",
        "CARTEIRA_IMPRE",
        "CARTEIRA_IMPRESS",
        "CARTEIRA_IMP",
    ):
        if nome in df.columns:
            return nome
    for c in df.columns:
        cu = str(c).strip().upper()
        if "CARTEIRA" in cu and "IMP" in cu:
            return c
    return None


def serie_carteira_normalizada(s: pd.Series) -> pd.Series:
    raw = s.astype(str).str.upper().str.strip()
    raw = raw.replace({"NAN": "", "NONE": "", "<NA>": ""})
    mapa = {
        "S": "SIM",
        "SIM": "SIM",
        "YES": "SIM",
        "Y": "SIM",
        "1": "SIM",
        "TRUE": "SIM",
        "N": "NAO",
        "NAO": "NAO",
        "NÃO": "NAO",
        "NO": "NAO",
        "0": "NAO",
        "FALSE": "NAO",
    }
    return raw.replace(mapa)


def sanitizar_coluna_erro_rfb(series: pd.Series) -> pd.Series:
    num = pd.to_numeric(series, errors="coerce")
    st = series.astype(str).str.strip()
    st = st.replace({"nan": "", "None": "", "<NA>": "", "<nat>": ""})
    low = st.str.lower()
    placeholders = frozenset(
        {
            "",
            "-",
            "—",
            "ok",
            "sem erro",
            "nenhum",
            ".",
            "0",
            "0.0",
            "0.00",
            "false",
            "none",
            "nao",
            "não",
            "no",
        }
    )
    eh_placeholder = low.isin(placeholders)
    eh_zero_num = num.notna() & (num == 0)
    return st.where(~(eh_placeholder | eh_zero_num), "")
