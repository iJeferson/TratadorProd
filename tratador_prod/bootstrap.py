"""Composition Root — injeção de dependências (DIP)."""

from __future__ import annotations

from dataclasses import dataclass

from tratador_prod.dashboard.app_factory import DashAppFactory
from tratador_prod.data.repository import InMemoryDashboardRepository
from tratador_prod.io.csv_reader import CsvRobustReader
from tratador_prod.io.excel_exporter import OpenpyxlExcelExporter
from tratador_prod.processing.pipeline import DataFramePipeline
from tratador_prod.services.csv_processing import CsvProcessingService
from tratador_prod.services.dash_launcher import DashLauncherService


@dataclass
class ApplicationContainer:
    repository: InMemoryDashboardRepository
    csv_processing: CsvProcessingService
    dash_launcher: DashLauncherService


def build_container() -> ApplicationContainer:
    repository = InMemoryDashboardRepository()
    csv_reader = CsvRobustReader()
    pipeline = DataFramePipeline()
    excel_exporter = OpenpyxlExcelExporter()
    csv_processing = CsvProcessingService(
        repository=repository,
        csv_reader=csv_reader,
        pipeline=pipeline,
        excel_exporter=excel_exporter,
    )
    dash_launcher = DashLauncherService(
        repository=repository,
        app_factory=DashAppFactory(repository),
    )
    return ApplicationContainer(
        repository=repository,
        csv_processing=csv_processing,
        dash_launcher=dash_launcher,
    )
