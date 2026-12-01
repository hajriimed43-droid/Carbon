"""Scope 1 : émissions directes (combustion fixe et mobile, procédés, fuites de fluides)."""

import pandas as pd

from carbon_cockpit.calculations.common import apply_emission_factors, select_scope
from carbon_cockpit.models import Scope


def compute_scope1(activities: pd.DataFrame, factors: pd.DataFrame) -> pd.DataFrame:
    """Calcule les émissions du scope 1.

    Pour les fuites de fluides frigorigènes, la quantité est la masse rechargée (kg)
    et le facteur est le PRG (pouvoir de réchauffement global) du fluide.
    """
    return apply_emission_factors(select_scope(activities, Scope.SCOPE_1), factors)
