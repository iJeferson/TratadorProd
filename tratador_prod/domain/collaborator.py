"""Chave estável de colaborador/operador."""

from __future__ import annotations

import re

import pandas as pd


def chave_colaborador(val) -> str:
    """Evita 123 vs 123.0 vs '123' ao filtrar/agrupar."""
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return ""
    s = str(val).strip()
    if not s or s.lower() in ("nan", "none", "<na>", "<nat>"):
        return ""
    if re.match(r"^-?\d+(\.0+)?$", s):
        try:
            return str(int(float(s)))
        except ValueError:
            pass
    return s
