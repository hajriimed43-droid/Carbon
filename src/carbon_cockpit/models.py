"""Référentiels du GHG Protocol : scopes et catégories d'émissions."""

from enum import IntEnum


class Scope(IntEnum):
    SCOPE_1 = 1  # Émissions directes
    SCOPE_2 = 2  # Émissions indirectes liées à l'énergie achetée
    SCOPE_3 = 3  # Autres émissions indirectes (chaîne de valeur)


SCOPE_LABELS: dict[int, str] = {
    1: "Scope 1 — Émissions directes",
    2: "Scope 2 — Énergie achetée",
    3: "Scope 3 — Chaîne de valeur",
}

SCOPE1_CATEGORIES: dict[str, str] = {
    "combustion_fixe": "Combustion fixe (chaudières, groupes électrogènes)",
    "combustion_mobile": "Combustion mobile (flotte de véhicules)",
    "procedes": "Procédés industriels",
    "fugitives": "Émissions fugitives (fluides frigorigènes)",
}

SCOPE2_CATEGORIES: dict[str, str] = {
    "electricite": "Électricité achetée",
    "chaleur_vapeur": "Chaleur / vapeur achetée",
    "froid": "Froid acheté",
}

# Les 15 catégories du Scope 3 (GHG Protocol Corporate Value Chain Standard).
SCOPE3_CATEGORIES: dict[str, str] = {
    "1": "Achats de biens et services",
    "2": "Biens immobilisés",
    "3": "Combustibles et énergie (hors scopes 1 et 2)",
    "4": "Transport et distribution amont",
    "5": "Déchets générés",
    "6": "Déplacements professionnels",
    "7": "Déplacements domicile-travail",
    "8": "Actifs loués en amont",
    "9": "Transport et distribution aval",
    "10": "Transformation des produits vendus",
    "11": "Utilisation des produits vendus",
    "12": "Fin de vie des produits vendus",
    "13": "Actifs loués en aval",
    "14": "Franchises",
    "15": "Investissements",
}

CATEGORIES_BY_SCOPE: dict[int, dict[str, str]] = {
    1: SCOPE1_CATEGORIES,
    2: SCOPE2_CATEGORIES,
    3: SCOPE3_CATEGORIES,
}
