"""Componentes KPI do dashboard."""


def kpi_card(titulo: str, valor: str, subtitulo: str = ""):
    from dash import html

    kids = [
        html.Div(
            titulo,
            style={
                "fontSize": "clamp(10px, 1.6vw, 12px)",
                "color": "#64748b",
                "fontWeight": "600",
                "letterSpacing": "0.06em",
                "textTransform": "uppercase",
            },
        ),
        html.Div(
            valor,
            style={
                "fontSize": "clamp(20px, 3.5vw, 28px)",
                "fontWeight": "700",
                "color": "#0f172a",
                "lineHeight": 1.15,
            },
        ),
    ]
    if subtitulo:
        kids.append(
            html.Div(
                subtitulo,
                style={
                    "fontSize": "clamp(10px, 1.5vw, 11px)",
                    "color": "#888",
                    "marginTop": "6px",
                    "lineHeight": 1.3,
                },
            )
        )
    return html.Div(
        style={
            "backgroundColor": "#ffffff",
            "borderRadius": "14px",
            "padding": "clamp(12px, 2.2vw, 20px)",
            "border": "1px solid #e2e8f0",
            "boxShadow": "0 4px 14px rgba(15, 23, 42, 0.06)",
            "textAlign": "center",
            "minWidth": 0,
            "maxWidth": "100%",
        },
        children=kids,
    )
