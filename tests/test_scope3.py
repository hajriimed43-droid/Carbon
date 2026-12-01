import pytest

from carbon_cockpit.calculations import compute_scope3
from carbon_cockpit.exceptions import DataValidationError


def test_scope3_computes_and_labels_category(activities, factors):
    result = compute_scope3(activities, factors)

    assert result["emissions_tco2e"].tolist() == pytest.approx([0.03])
    assert result["categorie_libelle"].iloc[0] == "Cat. 6 — Déplacements professionnels"


def test_scope3_rejects_category_outside_1_to_15(activities, factors):
    activities.loc[4, "categorie"] = "16"

    with pytest.raises(DataValidationError):
        compute_scope3(activities, factors)
