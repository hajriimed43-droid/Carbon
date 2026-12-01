"""Agrégations du bilan pour le tableau de bord et les exports."""

import pandas as pd

from carbon_cockpit.models import Scope


def emissions_by_scope(inventory: pd.DataFrame) -> pd.Series:
    """Total des émissions (tCO2e) par scope ; les scopes sans données valent 0."""
    totals = inventory.groupby("scope")["emissions_tco2e"].sum()
    return totals.reindex([s.value for s in Scope], fill_value=0.0)


def monthly_emissions(inventory: pd.DataFrame) -> pd.DataFrame:
    """Émissions par mois et par scope (une ligne par mois, une colonne par scope)."""
    monthly = (
        inventory.assign(mois=inventory["date"].dt.to_period("M").dt.to_timestamp())
        .pivot_table(
            index="mois",
            columns="scope",
            values="emissions_tco2e",
            aggfunc="sum",
            fill_value=0.0,
        )
        .reindex(columns=[s.value for s in Scope], fill_value=0.0)
    )
    monthly.columns.name = None
    return monthly


def emissions_by_category(inventory: pd.DataFrame) -> pd.DataFrame:
    """Émissions par poste (scope + catégorie), triées par ordre décroissant."""
    return (
        inventory.groupby(["scope", "categorie_libelle"], as_index=False)["emissions_tco2e"]
        .sum()
        .sort_values("emissions_tco2e", ascending=False, ignore_index=True)
    )
