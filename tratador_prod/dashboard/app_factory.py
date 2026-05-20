"""Factory Pattern — cria app Dash com callbacks ligados ao repository."""

from __future__ import annotations

import pandas as pd

from tratador_prod.dashboard.assets import CSS_FULLBLEED, SCRIPT_CALENDARIO_PT_BR
from tratador_prod.dashboard.charts_builder import DashboardChartsBuilder
from tratador_prod.data.repository import DataFrameRepository
from tratador_prod.domain.collaborator import chave_colaborador
from tratador_prod.domain.datetime_filter import filtrar_dataframe_dashboard


class DashAppFactory:
    def __init__(self, repository: DataFrameRepository) -> None:
        self._repository = repository
        self._charts = DashboardChartsBuilder()

    def create(self):
        try:
            from dash import Dash, dcc, html, Input, Output, State, callback
        except ImportError:
            return None

        app = Dash(
            __name__,
            suppress_callback_exceptions=True,
            meta_tags=[
                {
                    "name": "viewport",
                    "content": "width=device-width, initial-scale=1, viewport-fit=cover, maximum-scale=5",
                }
            ],
        )
        app.title = "Dashboard — Atendimentos"
        self._inject_assets(app)

        app.layout = html.Div(
            className="dash-body",
            style={
                "fontFamily": "'DM Sans', 'Segoe UI', system-ui, sans-serif",
                "width": "100%",
                "maxWidth": "100%",
                "minHeight": "100vh",
                "boxSizing": "border-box",
                "margin": 0,
                "padding": "clamp(12px, 2.5vw, 32px)",
                "background": "linear-gradient(165deg, #f1f5f9 0%, #e2e8f0 45%, #f8fafc 100%)",
            },
            children=[
                html.H1(
                    "Indicadores de atendimento",
                    style={
                        "marginBottom": "clamp(12px, 2vw, 20px)",
                        "color": "#0f172a",
                        "fontSize": "clamp(1.15rem, 4.2vw, 1.95rem)",
                        "fontWeight": "700",
                        "letterSpacing": "-0.02em",
                        "lineHeight": 1.25,
                        "wordBreak": "break-word",
                        "maxWidth": "100%",
                    },
                ),
                html.Div(
                    className="dash-filtros-grid",
                    style={
                        "marginBottom": "clamp(16px, 2.5vw, 24px)",
                        "position": "relative",
                        "zIndex": 2,
                        "isolation": "isolate",
                    },
                    children=[
                        html.Div(
                            className="dash-filter-card",
                            children=[
                                html.Label("Posto"),
                                dcc.Dropdown(
                                    id="filtro-posto",
                                    clearable=False,
                                    searchable=True,
                                    placeholder="Buscar posto…",
                                    optionHeight=36,
                                    style={"width": "100%"},
                                ),
                            ],
                        ),
                        html.Div(
                            className="dash-filter-card",
                            children=[
                                html.Label("Operador"),
                                dcc.Dropdown(
                                    id="filtro-operador",
                                    clearable=False,
                                    searchable=True,
                                    placeholder="Buscar operador…",
                                    optionHeight=36,
                                    style={"width": "100%"},
                                ),
                            ],
                        ),
                        html.Div(
                            className="dash-filter-card",
                            children=[
                                html.Label("Data inicial"),
                                dcc.DatePickerSingle(
                                    id="filtro-ini",
                                    display_format="DD/MM/YYYY",
                                    month_format="MMMM YYYY",
                                    first_day_of_week=1,
                                    placeholder="Selecione a data",
                                ),
                            ],
                        ),
                        html.Div(
                            className="dash-filter-card",
                            children=[
                                html.Label("Data final"),
                                dcc.DatePickerSingle(
                                    id="filtro-fim",
                                    display_format="DD/MM/YYYY",
                                    month_format="MMMM YYYY",
                                    first_day_of_week=1,
                                    placeholder="Selecione a data",
                                ),
                            ],
                        ),
                        html.Div(
                            className="dash-filter-card",
                            children=[
                                html.Label("Hora inicial (opcional)"),
                                dcc.Input(
                                    id="filtro-hora-ini",
                                    type="time",
                                    step=60,
                                    style={"width": "100%"},
                                ),
                            ],
                        ),
                        html.Div(
                            className="dash-filter-card",
                            children=[
                                html.Label("Hora final (opcional)"),
                                dcc.Input(
                                    id="filtro-hora-fim",
                                    type="time",
                                    step=60,
                                    style={"width": "100%"},
                                ),
                            ],
                        ),
                    ],
                ),
                html.Div(
                    id="kpi-row",
                    className="dash-kpi-grid",
                    style={
                        "boxSizing": "border-box",
                        "marginBottom": "clamp(16px, 2vw, 22px)",
                    },
                ),
                dcc.Loading(
                    id="loading-graficos",
                    type="circle",
                    children=html.Div(
                        id="graficos-container",
                        className="dash-graficos-grid",
                        style={
                            "boxSizing": "border-box",
                            "position": "relative",
                            "zIndex": 0,
                        },
                    ),
                ),
                dcc.Interval(id="tick-inicial", interval=500, max_intervals=1),
            ],
        )

        repo = self._repository

        @callback(
            Output("filtro-posto", "options"),
            Output("filtro-posto", "value"),
            Output("filtro-ini", "date"),
            Output("filtro-fim", "date"),
            Output("filtro-hora-ini", "value"),
            Output("filtro-hora-fim", "value"),
            Input("tick-inicial", "n_intervals"),
        )
        def popular_posto_e_datas(_):
            df = repo.get()
            if df is None or df.empty:
                return [], None, None, None, "", ""
            opts_posto = [{"label": "Todos", "value": "__all__"}]
            if "POSTO" in df.columns:
                for p in sorted(df["POSTO"].dropna().astype(str).unique()):
                    if p and p != "nan":
                        opts_posto.append({"label": p, "value": p})
            dmin = dmax = None
            if "DT_ATENDIMENTO" in df.columns:
                s = df["DT_ATENDIMENTO"].dropna()
                if not s.empty:
                    dmin = s.min().date().isoformat()
                    dmax = s.max().date().isoformat()
            return opts_posto, "__all__", dmin, dmax, "", ""

        @callback(
            Output("filtro-operador", "options"),
            Output("filtro-operador", "value"),
            Input("filtro-posto", "value"),
            Input("tick-inicial", "n_intervals"),
            State("filtro-operador", "value"),
        )
        def operadores_do_posto(posto, _tick, operador_atual):
            df = repo.get()
            if df is None or df.empty:
                return [], None
            base = df
            if posto and posto != "__all__" and "POSTO" in base.columns:
                base = base[base["POSTO"].astype(str).str.strip() == str(posto).strip()]
            opts = [{"label": "Todos", "value": "__all__"}]
            if "OPERADOR" in base.columns:
                por_chave: dict[str, str] = {}
                for raw in base["OPERADOR"].dropna():
                    k = chave_colaborador(raw)
                    if not k:
                        continue
                    rotulo = str(raw).strip()
                    if k not in por_chave or len(rotulo) > len(por_chave[k]):
                        por_chave[k] = rotulo
                for k in sorted(por_chave.keys(), key=lambda x: por_chave[x].lower()):
                    opts.append({"label": por_chave[k], "value": k})
            valores = [o["value"] for o in opts]
            if operador_atual:
                oc = chave_colaborador(operador_atual)
                if oc and oc in valores:
                    return opts, oc
                if operador_atual in valores:
                    return opts, operador_atual
            return opts, "__all__"

        charts = self._charts

        @callback(
            Output("kpi-row", "children"),
            Output("graficos-container", "children"),
            Input("filtro-posto", "value"),
            Input("filtro-operador", "value"),
            Input("filtro-ini", "date"),
            Input("filtro-fim", "date"),
            Input("filtro-hora-ini", "value"),
            Input("filtro-hora-fim", "value"),
        )
        def atualizar_dashboard(posto, operador, d_ini, d_fim, h_ini, h_fim):
            df = repo.get()
            if df is None:
                return charts.build(pd.DataFrame())
            d = filtrar_dataframe_dashboard(df, posto, operador, d_ini, d_fim, h_ini, h_fim)
            return charts.build(d)

        return app

    @staticmethod
    def _inject_assets(app) -> None:
        if "<html>" in app.index_string:
            app.index_string = app.index_string.replace("<html>", '<html lang="pt-BR">', 1)
        if "{%favicon%}" in app.index_string:
            app.index_string = app.index_string.replace(
                "{%favicon%}",
                "{%favicon%}\n        "
                '<link rel="preconnect" href="https://fonts.googleapis.com">'
                '\n        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
                '\n        <link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700&display=swap" rel="stylesheet">',
                1,
            )
        if "</head>" in app.index_string:
            app.index_string = app.index_string.replace(
                "</head>",
                '<meta http-equiv="content-language" content="pt-BR" />'
                f"<style>{CSS_FULLBLEED}</style>{SCRIPT_CALENDARIO_PT_BR}</head>",
                1,
            )
        elif "{%css%}" in app.index_string:
            app.index_string = app.index_string.replace(
                "{%css%}",
                "{%css%}<style>" + CSS_FULLBLEED + "</style>",
                1,
            )
