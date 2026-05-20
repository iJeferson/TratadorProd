"""Utilitários de data/hora para filtros do dashboard."""

from __future__ import annotations

import pandas as pd

from tratador_prod.domain.collaborator import chave_colaborador


def serie_dt_atendimento_filtro(s: pd.Series) -> pd.Series:
    t = pd.to_datetime(s, errors="coerce")
    try:
        if getattr(t.dtype, "tz", None) is not None:
            t = t.dt.tz_localize(None)
    except (TypeError, ValueError, AttributeError):
        pass
    return t


def normalizar_hora_filtro(hora: str | None) -> str:
    if not hora:
        return ""
    h = str(hora).strip()
    if not h:
        return ""
    if h.count(":") == 1:
        h = f"{h}:00"
    return h


def filtrar_dataframe_dashboard(
    df: pd.DataFrame,
    posto: str | None,
    operador: str | None,
    data_ini: str | None,
    data_fim: str | None,
    hora_ini: str | None = None,
    hora_fim: str | None = None,
) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame()
    d = df.copy()
    if posto and posto != "__all__" and "POSTO" in d.columns:
        d = d[d["POSTO"].astype(str).str.strip() == str(posto).strip()]
    if operador and operador != "__all__" and "OPERADOR" in d.columns:
        chave = chave_colaborador(operador)
        if chave:
            chaves_serie = d["OPERADOR"].map(chave_colaborador)
            d = d[chaves_serie == chave]
    if "DT_ATENDIMENTO" in d.columns:
        dt = serie_dt_atendimento_filtro(d["DT_ATENDIMENTO"])
        hi = normalizar_hora_filtro(hora_ini)
        hf = normalizar_hora_filtro(hora_fim)
        mask = pd.Series(True, index=d.index)
        if data_ini:
            if hi:
                mask &= dt >= pd.Timestamp(f"{data_ini}T{hi}")
            else:
                mask &= dt >= pd.Timestamp(data_ini)
        if data_fim:
            if hf:
                mask &= dt <= pd.Timestamp(f"{data_fim}T{hf}")
            else:
                mask &= dt < pd.Timestamp(data_fim) + pd.Timedelta(days=1)
        d = d[mask.fillna(False)]
    return d
