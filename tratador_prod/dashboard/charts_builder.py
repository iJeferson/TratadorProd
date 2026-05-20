"""Builder Pattern — monta KPIs e gráficos a partir do DataFrame filtrado."""

from __future__ import annotations

import pandas as pd

from tratador_prod.dashboard.kpi import kpi_card
from tratador_prod.domain.collaborator import chave_colaborador
from tratador_prod.domain.columns import coluna_carteira, serie_carteira_normalizada


class DashboardChartsBuilder:
    CHART_STD_H = 400
    BAR_H = 20
    PAD_V = 100
    PLOT_MIN_H = 260

    def __init__(self) -> None:
        self._gcfg = {
            "responsive": True,
            "displayModeBar": True,
            "displaylogo": False,
            "scrollZoom": True,
        }

    def build(self, d: pd.DataFrame) -> tuple[list, list]:
        from dash import dcc, html
        import plotly.express as px

        if d.empty:
            msg = html.P("Sem dados para os filtros (processe um CSV antes).")
            return [msg], [html.P("Carregue e trate um arquivo na janela principal.")]

        n = len(d)
        kpis = [kpi_card("Protocolos", f"{n:,}".replace(",", "."))]

        if "POSTO" in d.columns:
            n_postos = d["POSTO"].dropna().astype(str).str.strip()
            n_postos = n_postos[n_postos.ne("") & n_postos.str.lower().ne("nan")].nunique()
            kpis.append(kpi_card("Postos", str(int(n_postos))))

        if "OPERADOR" in d.columns:
            ch_op = d["OPERADOR"].map(chave_colaborador)
            ch_op = ch_op[ch_op.ne("")]
            kpis.append(kpi_card("Operadores", str(int(ch_op.nunique()))))

        col_cart = coluna_carteira(d)
        if col_cart is not None:
            cnorm = serie_carteira_normalizada(d[col_cart])
            n_carteira = int((cnorm == "SIM").sum())
            kpis.append(
                kpi_card("Carteiras impressas", f"{n_carteira:,}".replace(",", "."))
            )

        dias_u = 0
        if "DT_ATENDIMENTO" in d.columns:
            dh_k = d["DT_ATENDIMENTO"].dropna()
            if not dh_k.empty:
                dias_u = int(dh_k.dt.normalize().nunique())
                kpis.append(kpi_card("Dias c/ atend.", str(dias_u)))
                if dias_u:
                    kpis.append(kpi_card("Média atend. / dia", f"{n / dias_u:.1f}"))

        graficos: list = []

        if "POSTO" in d.columns:
            c = (
                d.groupby(d["POSTO"].astype(str), dropna=False)
                .size()
                .reset_index(name="qtd")
                .sort_values("qtd", ascending=True)
            )
            n_p = len(c)
            plot_h_vol = self.PAD_V + max(1, n_p) * self.BAR_H
            fig = px.bar(
                c,
                x="qtd",
                y="POSTO",
                orientation="h",
                title=f"Volume por posto ({n_p} posto{'s' if n_p != 1 else ''})",
                labels={"qtd": "Atendimentos", "POSTO": "Posto"},
            )
            fig.update_traces(marker_color="#4f46e5", marker_line_width=0)
            fig.update_layout(bargap=0.15)
            fig.update_yaxes(automargin=True, tickfont=dict(size=10))
            fig.update_xaxes(automargin=True)
            graficos.append(self._wrap_graph_scroll(fig, plot_h_vol))

        if "OPERADOR" in d.columns:
            _tmp_op = d[["OPERADOR"]].copy()
            _tmp_op["_k"] = _tmp_op["OPERADOR"].map(chave_colaborador)
            _tmp_op = _tmp_op[_tmp_op["_k"].ne("")]
            c = (
                _tmp_op.groupby("_k", as_index=False)
                .agg(qtd=("OPERADOR", "size"), OPERADOR=("OPERADOR", "first"))
                .sort_values("qtd", ascending=True)
            )
            n_o = len(c)
            plot_h_op = self.PAD_V + max(1, n_o) * self.BAR_H
            fig2 = px.bar(
                c,
                x="qtd",
                y="OPERADOR",
                orientation="h",
                title=f"Volume por operador ({n_o})",
                labels={"qtd": "Quantidade", "OPERADOR": "Operador"},
            )
            fig2.update_traces(marker_color="#6366f1", marker_line_width=0)
            fig2.update_layout(bargap=0.15)
            fig2.update_yaxes(automargin=True, tickfont=dict(size=10))
            graficos.append(self._wrap_graph_scroll(fig2, plot_h_op))

        if col_cart is not None:
            pie_df = serie_carteira_normalizada(d[col_cart]).value_counts().reset_index()
            pie_df.columns = ["status", "qtd"]
            fig3 = px.pie(
                pie_df,
                names="status",
                values="qtd",
                title="Carteira impressa (todas as respostas)",
            )
            fig3.update_traces(
                marker=dict(line=dict(color="#ffffff", width=2)),
                textinfo="percent+label",
                textfont_size=11,
            )
            graficos.append(self._wrap_graph(fig3, self.CHART_STD_H))

        if "DT_ATENDIMENTO" in d.columns:
            dh = d["DT_ATENDIMENTO"].dropna()
            if not dh.empty:
                por_hora = dh.dt.hour.value_counts().sort_index().reset_index()
                por_hora.columns = ["hora", "qtd"]
                fig4 = px.bar(
                    por_hora,
                    x="hora",
                    y="qtd",
                    title="Distribuição por hora do início do atendimento",
                    labels={"hora": "Hora", "qtd": "Atendimentos"},
                )
                fig4.update_traces(marker_color="#0ea5e9", marker_line_width=0)
                graficos.append(self._wrap_graph(fig4, self.CHART_STD_H))

                por_dia = dh.dt.date.value_counts().sort_index().reset_index()
                por_dia.columns = ["dia", "qtd"]
                por_dia["dia"] = pd.to_datetime(por_dia["dia"])
                fig5 = px.line(
                    por_dia,
                    x="dia",
                    y="qtd",
                    markers=True,
                    title="Atendimentos por dia",
                    labels={"dia": "Data", "qtd": "Quantidade"},
                )
                fig5.update_traces(
                    line_color="#0d9488",
                    line_width=2.5,
                    marker=dict(size=7, color="#0d9488", line=dict(width=0)),
                )
                graficos.append(self._wrap_graph(fig5, self.CHART_STD_H))

        if "IDADE_ATENDIMENTO" in d.columns:
            idades = d["IDADE_ATENDIMENTO"].dropna()
            if not idades.empty:
                fig6 = px.histogram(
                    idades.astype(float),
                    nbins=20,
                    title="Distribuição de idade no atendimento",
                    labels={"value": "Idade (anos)"},
                )
                fig6.update_layout(
                    showlegend=False,
                    yaxis_title="Frequência",
                    xaxis_title="Idade (anos)",
                )
                fig6.update_traces(marker_color="#64748b")
                graficos.append(self._wrap_graph(fig6, self.CHART_STD_H))

        return kpis, graficos

    def _layout_base(self, fig, plot_h: int) -> None:
        ph = int(plot_h)
        fig.update_layout(
            height=ph,
            autosize=True,
            template="plotly_white",
            paper_bgcolor="#fafafa",
            plot_bgcolor="#ffffff",
            font=dict(
                family="'DM Sans', 'Segoe UI', system-ui, sans-serif",
                size=11,
                color="#475569",
            ),
            title=dict(
                font=dict(size=max(12, min(15, int(ph * 0.035))), color="#0f172a"),
                x=0.5,
                xanchor="center",
            ),
            margin=dict(
                l=max(40, min(52, int(ph * 0.12))),
                r=max(12, min(28, int(ph * 0.07))),
                t=max(48, min(68, int(ph * 0.16))),
                b=max(36, min(52, int(ph * 0.12))),
            ),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                x=0.5,
                xanchor="center",
                font=dict(size=11),
            ),
            xaxis=dict(gridcolor="#f1f5f9", zeroline=False, linecolor="#e2e8f0"),
            yaxis=dict(gridcolor="#f1f5f9", zeroline=False, linecolor="#e2e8f0"),
            modebar=dict(
                orientation="h",
                bgcolor="rgba(255,255,255,0.96)",
                activecolor="#4f46e5",
            ),
        )

    def _wrap_graph(self, fig, plot_height_px: int):
        from dash import dcc, html

        ph = max(int(plot_height_px), self.PLOT_MIN_H)
        self._layout_base(fig, ph)
        return html.Div(
            className="grafico-card",
            style={"width": "100%", "minWidth": 0},
            children=[
                dcc.Graph(
                    figure=fig,
                    config=self._gcfg,
                    className="grafico-plot-fill",
                    style={"width": "100%", "minWidth": 0},
                )
            ],
        )

    def _wrap_graph_scroll(self, fig, inner_plot_h: int):
        from dash import dcc, html

        iph = max(int(inner_plot_h), self.PLOT_MIN_H)
        self._layout_base(fig, iph)
        return html.Div(
            className="grafico-card",
            style={"width": "100%", "minWidth": 0},
            children=[
                html.Div(
                    className="grafico-scroll-body",
                    style={"overflowY": "auto", "overflowX": "hidden"},
                    children=[
                        dcc.Graph(
                            figure=fig,
                            config=self._gcfg,
                            style={
                                "width": "100%",
                                "height": f"{iph}px",
                                "minWidth": 0,
                            },
                        )
                    ],
                )
            ],
        )
