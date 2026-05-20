"""Use case: ler CSV, tratar, exportar Excel e persistir para dashboard."""

from __future__ import annotations

import os
from dataclasses import dataclass

from tratador_prod.data.repository import DataFrameRepository
from tratador_prod.io.csv_reader import CsvReader
from tratador_prod.io.excel_exporter import ExcelExporter
from tratador_prod.processing.pipeline import DataFramePipeline


@dataclass(frozen=True)
class ProcessResult:
    caminho_entrada: str
    caminho_saida: str
    linhas: int


class CsvProcessingService:
    def __init__(
        self,
        repository: DataFrameRepository,
        csv_reader: CsvReader,
        pipeline: DataFramePipeline,
        excel_exporter: ExcelExporter,
    ) -> None:
        self._repository = repository
        self._csv_reader = csv_reader
        self._pipeline = pipeline
        self._excel_exporter = excel_exporter

    def processar(self, caminho_csv: str) -> ProcessResult:
        df = self._csv_reader.read(caminho_csv)
        df = self._pipeline.run(df)
        self._repository.set(df)
        saida = os.path.splitext(caminho_csv)[0] + "_TRATADO.xlsx"
        self._excel_exporter.export(df, saida)
        return ProcessResult(
            caminho_entrada=caminho_csv,
            caminho_saida=saida,
            linhas=len(df),
        )
