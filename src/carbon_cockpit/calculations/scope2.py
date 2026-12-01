"""Scope 2 : émissions indirectes liées à l'énergie achetée (électricité, chaleur, froid).

Le GHG Protocol impose une double comptabilisation :

* **location-based** : facteur moyen du réseau de la zone géographique ;
* **market-based** : facteur issu des contrats d'achat (garanties d'origine, PPA...).
  À défaut de contrat, on utilise le mix résiduel, puis le facteur réseau.
"""

from typing import Literal

import pandas as pd

from carbon_cockpit.calculations.common import (
    KG_PER_TONNE,
    apply_emission_factors,
    select_scope,
)
from carbon_cockpit.models import Scope

Scope2Method = Literal["location", "market"]


def compute_scope2(
    activities: pd.DataFrame,
    factors: pd.DataFrame,
    method: Scope2Method = "location",
) -> pd.DataFrame:
    """Calcule les émissions du scope 2 selon les deux méthodes.

    Les colonnes ``emissions_location_tco2e`` et ``emissions_market_tco2e`` sont
    toujours présentes ; ``emissions_tco2e`` reprend celle de ``method``, qui sert
    aux totaux du tableau de bord.
    """
    if method not in ("location", "market"):
        raise ValueError(
            f"Méthode scope 2 inconnue : {method!r} (attendu : 'location' ou 'market')"
        )

    df = apply_emission_factors(select_scope(activities, Scope.SCOPE_2), factors)

    market_factor = (
        df["facteur_marche_kgco2e"]
        .astype("float64")
        .fillna(df["facteur_residuel_kgco2e"].astype("float64"))
        .fillna(df["facteur_kgco2e"])
    )
    df["emissions_location_tco2e"] = df["emissions_tco2e"]
    df["emissions_market_tco2e"] = df["quantite"] * market_factor / KG_PER_TONNE
    df["emissions_tco2e"] = df[f"emissions_{method}_tco2e"]
    return df
