"""Scope 3 : autres émissions indirectes de la chaîne de valeur (15 catégories).

Dans les fichiers d'activités, la colonne ``categorie`` contient le numéro de
catégorie du GHG Protocol (1 à 15), par ex. ``6`` pour les déplacements professionnels.
Les facteurs peuvent être physiques (t.km, passager.km...) ou monétaires (EUR).
"""

import pandas as pd

from carbon_cockpit.calculations.common import apply_emission_factors, select_scope
from carbon_cockpit.models import Scope


def compute_scope3(activities: pd.DataFrame, factors: pd.DataFrame) -> pd.DataFrame:
    """Calcule les émissions du scope 3."""
    df = apply_emission_factors(select_scope(activities, Scope.SCOPE_3), factors)
    df["categorie_libelle"] = "Cat. " + df["categorie"] + " — " + df["categorie_libelle"]
    return df
