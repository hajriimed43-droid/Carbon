"""Tableau de bord Streamlit.

Lancement : ``streamlit run src/carbon_cockpit/dashboard/app.py``
"""

import pandas as pd
import streamlit as st

from carbon_cockpit.calculations import build_inventory
from carbon_cockpit.config import FACTORS_FILE, SAMPLE_ACTIVITIES_FILE
from carbon_cockpit.dashboard.charts import category_bar_chart, monthly_stacked_chart
from carbon_cockpit.exceptions import CarbonCockpitError
from carbon_cockpit.ingestion import load_activities, load_emission_factors
from carbon_cockpit.models import SCOPE_LABELS, Scope
from carbon_cockpit.reporting import emissions_by_category, emissions_by_scope, monthly_emissions

SCOPE2_METHODS = {"Location-based": "location", "Market-based": "market"}
ALL_YEARS = "Toutes"
DETAIL_COLUMNS = [
    "date", "site", "scope", "categorie_libelle", "source", "quantite", "unite",
    "facteur_kgco2e", "emissions_tco2e",
]  # fmt: skip


@st.cache_data
def load_factors_cached(path: str) -> pd.DataFrame:
    return load_emission_factors(path)


@st.cache_data
def load_sample_activities_cached(path: str) -> pd.DataFrame:
    return load_activities(path)


def format_tco2e(value: float) -> str:
    """Format français : 1 234,5 tCO₂e."""
    return f"{value:,.1f}".replace(",", " ").replace(".", ",") + " tCO₂e"


def current_theme() -> str:
    theme = getattr(st.context, "theme", None)
    return "dark" if getattr(theme, "type", None) == "dark" else "light"


def filter_inventory(inventory: pd.DataFrame, sites: list[str], year: int | None) -> pd.DataFrame:
    mask = inventory["site"].isin(sites)
    if year is not None:
        mask &= inventory["date"].dt.year == year
    return inventory[mask]


def main() -> None:
    st.set_page_config(page_title="Carbon Cockpit", page_icon="🌍", layout="wide")
    st.title("Carbon Cockpit")
    st.caption("Suivi des émissions de gaz à effet de serre — scopes 1, 2 et 3 (GHG Protocol)")

    with st.sidebar:
        st.header("Données")
        uploaded = st.file_uploader("Fichier d'activités", type=["csv", "xlsx"])
        st.caption("Sans fichier, les données d'exemple sont utilisées.")
        method_label = st.radio(
            "Méthode du scope 2 retenue dans les totaux",
            list(SCOPE2_METHODS),
            help="Location-based : mix moyen du réseau. "
            "Market-based : facteurs contractuels (garanties d'origine, PPA) ou mix résiduel.",
        )

    try:
        factors = load_factors_cached(str(FACTORS_FILE))
        activities = (
            load_activities(uploaded)
            if uploaded is not None
            else load_sample_activities_cached(str(SAMPLE_ACTIVITIES_FILE))
        )
        inventory = build_inventory(activities, factors, SCOPE2_METHODS[method_label])
    except (CarbonCockpitError, FileNotFoundError) as exc:
        st.error(f"Impossible de calculer le bilan : {exc}")
        st.stop()

    if inventory.empty:
        st.info("Le fichier d'activités ne contient aucune ligne.")
        st.stop()

    # Filtres : une seule rangée au-dessus des graphiques.
    all_sites = sorted(inventory["site"].unique())
    years = sorted(inventory["date"].dt.year.unique(), reverse=True)
    col_year, col_sites = st.columns([1, 3])
    year_choice = col_year.selectbox("Année", years + [ALL_YEARS])
    sites = col_sites.multiselect("Sites", all_sites, default=all_sites)
    year = None if year_choice == ALL_YEARS else int(year_choice)

    selection = filter_inventory(inventory, sites, year)
    if selection.empty:
        st.info("Aucune donnée pour cette sélection.")
        st.stop()

    previous = None
    if year is not None and year - 1 in years:
        previous = emissions_by_scope(filter_inventory(inventory, sites, year - 1))

    render_kpis(selection, previous)

    theme = current_theme()
    left, right = st.columns([3, 2])
    with left:
        st.subheader("Évolution mensuelle")
        st.plotly_chart(
            monthly_stacked_chart(monthly_emissions(selection), theme),
            theme=None,
            config={"displaylogo": False},
        )
    with right:
        st.subheader("Répartition par poste")
        st.plotly_chart(
            category_bar_chart(emissions_by_category(selection), theme),
            theme=None,
            config={"displaylogo": False},
        )

    render_tables(selection)


def render_kpis(selection: pd.DataFrame, previous: pd.Series | None) -> None:
    totals = emissions_by_scope(selection)
    grand_total = totals.sum()
    columns = st.columns(4)

    def delta(current: float, before: float | None) -> str | None:
        if before is None or before == 0:
            return None
        return f"{(current - before) / before:+.1%} vs N-1".replace(".", ",")

    columns[0].metric(
        "Total",
        format_tco2e(grand_total),
        delta(grand_total, None if previous is None else previous.sum()),
        delta_color="inverse",  # une baisse des émissions s'affiche en vert
    )
    for column, scope in zip(columns[1:], Scope, strict=True):
        share = totals[scope.value] / grand_total if grand_total else 0
        column.metric(
            SCOPE_LABELS[scope],
            format_tco2e(totals[scope.value]),
            delta(totals[scope.value], None if previous is None else previous[scope.value]),
            delta_color="inverse",
            help=f"{share:.0%} du total",
        )

    scope2 = selection[selection["scope"] == Scope.SCOPE_2]
    if not scope2.empty:
        st.caption(
            "Scope 2 — location-based : "
            f"{format_tco2e(scope2['emissions_location_tco2e'].sum())} · market-based : "
            f"{format_tco2e(scope2['emissions_market_tco2e'].sum())}"
        )


def render_tables(selection: pd.DataFrame) -> None:
    with st.expander("Voir les données"):
        st.markdown("**Émissions par poste**")
        st.dataframe(
            emissions_by_category(selection).rename(
                columns={"categorie_libelle": "poste", "emissions_tco2e": "émissions (tCO₂e)"}
            ),
            hide_index=True,
        )
        st.markdown("**Détail des calculs**")
        st.dataframe(selection[DETAIL_COLUMNS], hide_index=True)

    st.download_button(
        "Exporter le détail (CSV)",
        # Séparateur « ; » et virgule décimale : s'ouvre directement dans Excel en français.
        selection.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
        file_name="bilan_carbone.csv",
        mime="text/csv",
    )


main()
