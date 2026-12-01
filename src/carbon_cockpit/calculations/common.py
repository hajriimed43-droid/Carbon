"""Calcul commun à tous les scopes : émissions = quantité × facteur d'émission."""

import pandas as pd

from carbon_cockpit.exceptions import (
    DataValidationError,
    MissingEmissionFactorError,
    UnitMismatchError,
)
from carbon_cockpit.models import CATEGORIES_BY_SCOPE, SCOPE_LABELS

KG_PER_TONNE = 1000


def select_scope(activities: pd.DataFrame, scope: int) -> pd.DataFrame:
    """Filtre les activités d'un scope et vérifie que leurs catégories sont connues."""
    df = activities[activities["scope"] == scope].copy()
    known = CATEGORIES_BY_SCOPE[scope]
    unknown = sorted(set(df["categorie"]) - set(known))
    if unknown:
        raise DataValidationError(
            f"Catégories inconnues pour le scope {scope} : {unknown}. "
            f"Valeurs acceptées : {list(known)}"
        )
    df["scope_libelle"] = SCOPE_LABELS[scope]
    df["categorie_libelle"] = df["categorie"].map(known)
    return df


def apply_emission_factors(activities: pd.DataFrame, factors: pd.DataFrame) -> pd.DataFrame:
    """Associe chaque activité à son facteur et calcule les émissions en tCO2e.

    Ajoute la colonne ``emissions_tco2e``. Lève une erreur si un facteur manque
    ou si l'unité de l'activité diffère de celle du facteur.
    """
    merged = activities.merge(
        factors.rename(columns={"unite": "unite_facteur"}),
        on="source",
        how="left",
        validate="many_to_one",
    )

    missing = merged["facteur_kgco2e"].isna()
    if missing.any():
        sources = sorted(merged.loc[missing, "source"].unique())
        raise MissingEmissionFactorError(f"Aucun facteur d'émission pour : {sources}")

    mismatch = merged["unite"] != merged["unite_facteur"]
    if mismatch.any():
        pairs = (
            merged.loc[mismatch, ["source", "unite", "unite_facteur"]]
            .drop_duplicates()
            .to_dict("records")
        )
        raise UnitMismatchError(f"Unités incohérentes entre activités et facteurs : {pairs}")

    merged["emissions_tco2e"] = merged["quantite"] * merged["facteur_kgco2e"] / KG_PER_TONNE
    return merged.drop(columns="unite_facteur")
