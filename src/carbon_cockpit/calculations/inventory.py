"""Bilan complet : assemble les résultats des trois scopes dans un seul tableau."""

import pandas as pd

from carbon_cockpit.calculations.scope1 import compute_scope1
from carbon_cockpit.calculations.scope2 import Scope2Method, compute_scope2
from carbon_cockpit.calculations.scope3 import compute_scope3


def build_inventory(
    activities: pd.DataFrame,
    factors: pd.DataFrame,
    scope2_method: Scope2Method = "location",
) -> pd.DataFrame:
    """Calcule les émissions de toutes les activités, une ligne par activité.

    La colonne ``emissions_tco2e`` est additionnable entre scopes ; pour le scope 2
    elle suit ``scope2_method``.
    """
    parts = [
        compute_scope1(activities, factors),
        compute_scope2(activities, factors, method=scope2_method),
        compute_scope3(activities, factors),
    ]
    non_empty = [part for part in parts if not part.empty]
    if not non_empty:
        return parts[0]
    return pd.concat(non_empty, ignore_index=True)
