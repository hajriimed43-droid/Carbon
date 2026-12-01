"""Erreurs métier levées lors du chargement et du calcul."""


class CarbonCockpitError(ValueError):
    """Erreur de base du projet."""


class DataValidationError(CarbonCockpitError):
    """Fichier de données mal formé (colonnes manquantes, valeurs invalides...)."""


class MissingEmissionFactorError(CarbonCockpitError):
    """Une source d'activité n'a pas de facteur d'émission associé."""


class UnitMismatchError(CarbonCockpitError):
    """L'unité de l'activité ne correspond pas à l'unité du facteur d'émission."""
