import pytest

from carbon_cockpit.calculations import compute_scope1
from carbon_cockpit.exceptions import (
    DataValidationError,
    MissingEmissionFactorError,
    UnitMismatchError,
)


def test_scope1_multiplies_quantity_by_factor(activities, factors):
    result = compute_scope1(activities, factors)

    assert len(result) == 2
    # 10 000 kWh × 0,2 kgCO2e/kWh = 2 t ; 2 kg × PRG 2000 = 4 t
    assert result["emissions_tco2e"].tolist() == pytest.approx([2.0, 4.0])


def test_missing_factor_raises(activities, factors):
    activities.loc[0, "source"] = "charbon"

    with pytest.raises(MissingEmissionFactorError, match="charbon"):
        compute_scope1(activities, factors)


def test_unit_mismatch_raises(activities, factors):
    activities.loc[0, "unite"] = "MWh"

    with pytest.raises(UnitMismatchError):
        compute_scope1(activities, factors)


def test_unknown_category_raises(activities, factors):
    activities.loc[0, "categorie"] = "inconnue"

    with pytest.raises(DataValidationError, match="inconnue"):
        compute_scope1(activities, factors)
