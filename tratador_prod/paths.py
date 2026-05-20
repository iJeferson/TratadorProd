"""Resolução de caminhos (script, PyInstaller _MEIPASS)."""

from __future__ import annotations

import os
import sys


def dir_recurso() -> str:
    """Pasta base de recursos: _MEIPASS no exe; raiz do projeto em desenvolvimento."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def caminho_icone() -> str:
    base = dir_recurso()
    candidatos = (
        os.path.join(base, "icone.ico"),
        os.path.join(base, "tratador_prod", "icone.ico"),
    )
    for p in candidatos:
        if os.path.isfile(p):
            return p
    return candidatos[0]
