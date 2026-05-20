"""Use case: subir servidor Dash e abrir navegador."""

from __future__ import annotations

import threading
import time
import webbrowser

from tratador_prod.config import PORTA_DASH
from tratador_prod.dashboard.app_factory import DashAppFactory
from tratador_prod.data.repository import DataFrameRepository


class DashLauncherService:
    def __init__(
        self,
        repository: DataFrameRepository,
        app_factory: DashAppFactory,
        porta: int = PORTA_DASH,
    ) -> None:
        self._repository = repository
        self._app_factory = app_factory
        self._porta = porta
        self._thread_started = False

    def pode_abrir(self) -> bool:
        return self._repository.has_data()

    def abrir_dashboard(self) -> str | None:
        """
        Inicia servidor (thread daemon) e abre navegador.
        Retorna mensagem de erro ou None se ok.
        """
        if not self.pode_abrir():
            return "Processe um arquivo CSV primeiro para carregar os dados."
        app = self._app_factory.create()
        if app is None:
            return "Instale: pip install plotly dash"

        def rodar():
            if hasattr(app, "run"):
                app.run(debug=False, port=self._porta)
            else:
                app.run_server(debug=False, port=self._porta, use_reloader=False)

        if not self._thread_started:
            threading.Thread(target=rodar, daemon=True).start()
            self._thread_started = True
            time.sleep(1.2)
        webbrowser.open(f"http://127.0.0.1:{self._porta}/")
        return None
