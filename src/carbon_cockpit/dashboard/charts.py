"""Graphiques Plotly du tableau de bord, en mode clair ou sombre."""

from typing import Literal

import pandas as pd
import plotly.graph_objects as go

from carbon_cockpit.models import Scope

Theme = Literal["light", "dark"]

# Couleurs fixes par scope (la couleur suit le scope, jamais son rang) : trois premiers
# créneaux d'une palette catégorielle validée pour le daltonisme, déclinée par mode.
SCOPE_COLORS: dict[str, dict[int, str]] = {
    "light": {1: "#257de0", 2: "#f47230", 3: "#00b894"},
    "dark": {1: "#338ced", 2: "#e76624", 3: "#00a888"},
}

CHROME: dict[str, dict[str, str]] = {
    "light": {"surface": "#ffffff", "muted": "#666666", "grid": "#e7e7e7", "axis": "#c2c2c2"},
    "dark": {"surface": "#0e1117", "muted": "#9c9c9c", "grid": "#303030", "axis": "#474747"},
}

SCOPE_SHORT = {1: "Scope 1", 2: "Scope 2", 3: "Scope 3"}
FRENCH_MONTHS = [
    "janv.", "févr.", "mars", "avr.", "mai", "juin",
    "juil.", "août", "sept.", "oct.", "nov.", "déc.",
]  # fmt: skip
FONT = 'system-ui, -apple-system, "Segoe UI", sans-serif'
UNIT = "tCO₂e"


def monthly_stacked_chart(monthly: pd.DataFrame, theme: Theme = "light") -> go.Figure:
    """Barres empilées : émissions mensuelles par scope."""
    labels = [f"{FRENCH_MONTHS[d.month - 1]} {d.year}" for d in monthly.index]
    fig = go.Figure()
    for scope in Scope:
        name = SCOPE_SHORT[scope]
        fig.add_bar(
            x=labels,
            y=monthly[scope.value],
            name=name,
            marker={"color": SCOPE_COLORS[theme][scope], "line": _gap(theme)},
            hovertemplate=f"{name} : %{{y:,.1f}} {UNIT}<extra></extra>",
        )
    fig.update_layout(**_base_layout(theme), barmode="stack", hovermode="x unified", height=380)
    fig.update_xaxes(**_category_axis())
    fig.update_yaxes(**_value_axis(theme, UNIT))
    return fig


def category_bar_chart(by_category: pd.DataFrame, theme: Theme = "light") -> go.Figure:
    """Barres horizontales : émissions par poste, de la plus forte à la plus faible."""
    fig = go.Figure()
    for scope in Scope:
        subset = by_category[by_category["scope"] == scope.value]
        if subset.empty:
            continue
        fig.add_bar(
            x=subset["emissions_tco2e"],
            y=subset["categorie_libelle"],
            orientation="h",
            name=SCOPE_SHORT[scope],
            marker={"color": SCOPE_COLORS[theme][scope], "line": _gap(theme)},
            hovertemplate=f"%{{y}}<br>%{{x:,.1f}} {UNIT}<extra>{SCOPE_SHORT[scope]}</extra>",
        )
    fig.update_layout(
        **_base_layout(theme),
        barmode="stack",  # un poste n'appartient qu'à un scope : barres pleine largeur
        hovermode="closest",
        height=max(260, 34 * len(by_category) + 80),
    )
    fig.update_xaxes(**_value_axis(theme, UNIT))
    fig.update_yaxes(**_category_axis(), categoryorder="total ascending", automargin=True)
    return fig


def _base_layout(theme: Theme) -> dict:
    chrome = CHROME[theme]
    return {
        "template": "none",
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(0,0,0,0)",
        "font": {"family": FONT, "color": chrome["muted"], "size": 13},
        "separators": ", ",  # format français : 1 234,5
        "margin": {"l": 8, "r": 8, "t": 40, "b": 8},
        "legend": {
            "orientation": "h",
            "x": 0,
            "xanchor": "left",
            "y": 1.02,
            "yanchor": "bottom",
            "title_text": "",
        },
        "bargap": 0.3,
        "barcornerradius": 4,
    }


def _value_axis(theme: Theme, title: str) -> dict:
    chrome = CHROME[theme]
    return {
        "title_text": title,
        "showgrid": True,
        "gridcolor": chrome["grid"],
        "gridwidth": 1,
        "zeroline": True,
        "zerolinecolor": chrome["axis"],
        "showline": False,
        "rangemode": "tozero",
        "tickformat": ",.0f",
    }


def _category_axis() -> dict:
    return {"showgrid": False, "showline": False, "ticks": ""}


def _gap(theme: Theme) -> dict:
    """Fin liseré couleur du fond : sépare visuellement les segments empilés."""
    return {"color": CHROME[theme]["surface"], "width": 1}
