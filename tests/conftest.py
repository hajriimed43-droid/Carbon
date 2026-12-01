import pandas as pd
import pytest


@pytest.fixture
def factors() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "source": ["gaz_naturel", "R410A", "electricite_reseau", "train"],
            "unite": ["kWh", "kg", "kWh", "passager.km"],
            "facteur_kgco2e": [0.2, 2000.0, 0.5, 0.03],
            "facteur_residuel_kgco2e": [None, None, 0.6, None],
            "libelle": ["Gaz", "R410A", "Électricité", "Train"],
            "reference": ["test"] * 4,
        }
    )


@pytest.fixture
def activities() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.to_datetime(
                ["2025-01-31", "2025-07-31", "2025-01-31", "2025-01-31", "2025-02-28"]
            ),
            "site": ["A", "A", "A", "B", "A"],
            "scope": [1, 1, 2, 2, 3],
            "categorie": ["combustion_fixe", "fugitives", "electricite", "electricite", "6"],
            "source": ["gaz_naturel", "R410A", "electricite_reseau", "electricite_reseau", "train"],
            "quantite": [10_000.0, 2.0, 1_000.0, 1_000.0, 1_000.0],
            "unite": ["kWh", "kg", "kWh", "kWh", "passager.km"],
            # Site B a un contrat d'électricité renouvelable (facteur contractuel nul).
            "facteur_marche_kgco2e": [None, None, None, 0.0, None],
        }
    )
