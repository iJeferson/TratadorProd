"""Exportação formatada para Excel."""

from __future__ import annotations

from typing import Protocol

import pandas as pd


class ExcelExporter(Protocol):
    def export(self, df: pd.DataFrame, caminho_saida: str) -> None: ...


class OpenpyxlExcelExporter:
    def export(self, df: pd.DataFrame, caminho_saida: str) -> None:
        export = df.copy()
        export = export.drop(columns=["DATA_NASCIMENTO_STR"], errors="ignore")
        if "DATA_NASCIMENTO" in export.columns:
            export["DATA_NASCIMENTO"] = pd.to_datetime(
                export["DATA_NASCIMENTO"], errors="coerce"
            ).dt.strftime("%Y-%m-%d")

        with pd.ExcelWriter(caminho_saida, engine="openpyxl") as writer:
            export.to_excel(writer, index=False, sheet_name="Dados")
            ws = writer.sheets["Dados"]
            ws.auto_filter.ref = ws.dimensions

            header = {cell.value: cell.column_letter for cell in ws[1] if cell.value}
            texto_cols = {"PROTOCOLO", "CPF"}
            for nome, letter in header.items():
                if nome in texto_cols:
                    for row in range(2, ws.max_row + 1):
                        ws[f"{letter}{row}"].number_format = "@"

            for col in ws.columns:
                letter = col[0].column_letter
                nome = col[0].value
                max_len = 0
                for cell in col:
                    if cell.value is not None:
                        max_len = max(max_len, len(str(cell.value)))
                if nome == "ERRO_RFB":
                    ws.column_dimensions[letter].width = 20
                else:
                    ws.column_dimensions[letter].width = min(max_len + 2, 45)
