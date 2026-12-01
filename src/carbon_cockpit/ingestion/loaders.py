"""Chargement et validation des fichiers d'activités et de facteurs d'émission (CSV ou Excel)."""

from pathlib import Path
from typing import IO

import pandas as pd

from carbon_cockpit.exceptions import DataValidationError
from carbon_cockpit.models import Scope

ACTIVITY_COLUMNS = ["date", "site", "scope", "categorie", "source", "quantite", "unite"]
# Colonne facultative : facteur contractuel (kgCO2e/unité) pour le scope 2 « market-based ».
OPTIONAL_ACTIVITY_COLUMNS = ["facteur_marche_kgco2e"]

FACTOR_COLUMNS = ["source", "unite", "facteur_kgco2e"]
OPTIONAL_FACTOR_COLUMNS = ["facteur_residuel_kgco2e", "libelle", "reference"]

_TEXT_COLUMNS = {"site": str, "categorie": str, "source": str, "unite": str}


def load_activities(source: str | Path | IO) -> pd.DataFrame:
    """Charge les données d'activité (une ligne = une quantité consommée sur une période)."""
    df = _read_table(source, dtype=_TEXT_COLUMNS)
    _require_columns(df, ACTIVITY_COLUMNS, source)
    df = _add_missing_columns(df, OPTIONAL_ACTIVITY_COLUMNS)
    df = _strip_text(df, ["site", "categorie", "source", "unite"])

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["scope"] = pd.to_numeric(df["scope"], errors="coerce")
    df["quantite"] = pd.to_numeric(df["quantite"], errors="coerce")
    df["facteur_marche_kgco2e"] = pd.to_numeric(df["facteur_marche_kgco2e"], errors="coerce")

    _require_no_missing(df, ACTIVITY_COLUMNS, source)

    invalid_scopes = sorted(set(df["scope"]) - {s.value for s in Scope})
    if invalid_scopes:
        raise DataValidationError(f"Scopes invalides dans {_name(source)} : {invalid_scopes}")
    df["scope"] = df["scope"].astype(int)

    if (df["quantite"] < 0).any():
        raise DataValidationError(f"Quantités négatives dans {_name(source)}.")

    return df[ACTIVITY_COLUMNS + OPTIONAL_ACTIVITY_COLUMNS]


def load_emission_factors(source: str | Path | IO) -> pd.DataFrame:
    """Charge la table des facteurs d'émission (kgCO2e par unité d'activité)."""
    df = _read_table(source, dtype={"source": str, "unite": str})
    _require_columns(df, FACTOR_COLUMNS, source)
    df = _add_missing_columns(df, OPTIONAL_FACTOR_COLUMNS)
    df = _strip_text(df, ["source", "unite"])

    df["facteur_kgco2e"] = pd.to_numeric(df["facteur_kgco2e"], errors="coerce")
    df["facteur_residuel_kgco2e"] = pd.to_numeric(df["facteur_residuel_kgco2e"], errors="coerce")
    _require_no_missing(df, FACTOR_COLUMNS, source)

    duplicates = df.loc[df["source"].duplicated(), "source"].unique().tolist()
    if duplicates:
        raise DataValidationError(f"Sources en double dans {_name(source)} : {duplicates}")

    return df[FACTOR_COLUMNS + OPTIONAL_FACTOR_COLUMNS]


def _read_table(source: str | Path | IO, dtype: dict) -> pd.DataFrame:
    suffix = Path(_name(source)).suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(source, dtype=dtype)
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(source, dtype=dtype)
    raise DataValidationError(f"Format non supporté : {_name(source)} (attendu : .csv ou .xlsx)")


def _require_columns(df: pd.DataFrame, columns: list[str], source) -> None:
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise DataValidationError(f"Colonnes manquantes dans {_name(source)} : {missing}")


def _require_no_missing(df: pd.DataFrame, columns: list[str], source) -> None:
    empty = [c for c in columns if df[c].isna().any()]
    if empty:
        raise DataValidationError(
            f"Valeurs manquantes ou invalides dans {_name(source)}, colonnes : {empty}"
        )


def _add_missing_columns(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    for column in columns:
        if column not in df.columns:
            df[column] = None
    return df


def _strip_text(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    for column in columns:
        df[column] = df[column].str.strip()
    return df


def _name(source) -> str:
    return str(getattr(source, "name", source))
