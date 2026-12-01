"""Génère un fichier d'activités fictif (2 sites, 2 ans) pour tester le tableau de bord.

Usage : python scripts/generer_donnees_exemple.py
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / "data" / "sample" / "activites_exemple.csv"
YEARS = [2024, 2025]
COLUMNS = [
    "date", "site", "scope", "categorie", "source", "quantite", "unite", "facteur_marche_kgco2e",
]  # fmt: skip

# Saisonnalité (index 0 = janvier) : chauffage l'hiver, climatisation l'été.
HEATING = [1.6, 1.4, 1.0, 0.6, 0.2, 0.0, 0.0, 0.0, 0.1, 0.5, 1.1, 1.5]
COOLING = [0.8, 0.8, 0.85, 0.9, 1.0, 1.25, 1.45, 1.45, 1.2, 0.95, 0.85, 0.8]


def last_day_of_month(year: int, month: int) -> date:
    first_next = date(year + (month == 12), month % 12 + 1, 1)
    return first_next - timedelta(days=1)


def jitter(rng: random.Random, value: float, spread: float = 0.1) -> float:
    return value * rng.uniform(1 - spread, 1 + spread)


def rows_for_month(rng: random.Random, year: int, month: int) -> list[list]:
    d = last_day_of_month(year, month).isoformat()
    m = month - 1
    trend = 0.9 if year == 2025 else 1.0  # plan de sobriété en 2025
    rows = [
        # --- Siège (Tunis) ---
        [d, "Tunis", 1, "combustion_fixe", "gaz_naturel", jitter(rng, 6000 * HEATING[m] * trend), "kWh"],
        [d, "Tunis", 1, "combustion_mobile", "gazole", jitter(rng, 600), "L"],
        [d, "Tunis", 2, "electricite", "electricite_reseau", jitter(rng, 30000 * COOLING[m] * trend), "kWh"],
        [d, "Tunis", 3, "1", "achats_services", jitter(rng, 20000, 0.2), "EUR"],
        [d, "Tunis", 3, "6", "avion_court_courrier", jitter(rng, 4000, 0.5), "passager.km"],
        [d, "Tunis", 3, "6", "train", jitter(rng, 1500, 0.3), "passager.km"],
        [d, "Tunis", 3, "7", "voiture_thermique", jitter(rng, 25000 * (0.4 if month == 8 else 1), 0.05), "km"],
        # --- Usine (Sfax) ---
        [d, "Sfax", 1, "combustion_fixe", "fioul_domestique", jitter(rng, 3000 * trend), "L"],
        [d, "Sfax", 1, "combustion_mobile", "gazole", jitter(rng, 2500), "L"],
        [d, "Sfax", 3, "4", "fret_routier", jitter(rng, 50000, 0.15), "t.km"],
        [d, "Sfax", 3, "5", "dechets_enfouissement", jitter(rng, 8, 0.2), "t"],
    ]  # fmt: skip

    # Électricité de l'usine : en 2025, un tiers est couvert par un contrat solaire (PPA).
    electricity = jitter(rng, 120000 * COOLING[m])
    if year == 2025:
        rows.append([d, "Sfax", 2, "electricite", "electricite_reseau", electricity * 2 / 3, "kWh"])
        rows.append(
            [d, "Sfax", 2, "electricite", "electricite_reseau", electricity / 3, "kWh", 0.0]
        )
    else:
        rows.append([d, "Sfax", 2, "electricite", "electricite_reseau", electricity, "kWh"])

    if month == 7:  # recharge annuelle de la climatisation
        rows.append([d, "Tunis", 1, "fugitives", "R410A", jitter(rng, 3, 0.3), "kg"])
    if month == 3:  # renouvellement du parc informatique
        rows.append([d, "Tunis", 3, "2", "ordinateur_portable", 10, "unite"])

    return [_normalize(row) for row in rows]


def _normalize(row: list) -> list:
    row = row + [""] * (len(COLUMNS) - len(row))
    row[5] = round(row[5], 1)
    return row


def main() -> None:
    rng = random.Random(42)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(COLUMNS)
        for year in YEARS:
            for month in range(1, 13):
                writer.writerows(rows_for_month(rng, year, month))
    print(f"Fichier généré : {OUTPUT}")


if __name__ == "__main__":
    main()
