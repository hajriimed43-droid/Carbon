import pytest

from carbon_cockpit.calculations import compute_scope2


def test_location_based_uses_grid_factor(activities, factors):
    result = compute_scope2(activities, factors, method="location")

    # 1 000 kWh × 0,5 kgCO2e/kWh = 0,5 t pour chaque site
    assert result["emissions_tco2e"].tolist() == pytest.approx([0.5, 0.5])


def test_market_based_prefers_contract_then_residual_mix(activities, factors):
    result = compute_scope2(activities, factors, method="market").set_index("site")

    assert result.loc["A", "emissions_tco2e"] == pytest.approx(0.6)  # mix résiduel
    assert result.loc["B", "emissions_tco2e"] == pytest.approx(0.0)  # contrat renouvelable


def test_market_based_falls_back_to_grid_factor(activities, factors):
    factors["facteur_residuel_kgco2e"] = None

    result = compute_scope2(activities, factors, method="market").set_index("site")

    assert result.loc["A", "emissions_tco2e"] == pytest.approx(0.5)


def test_both_methods_always_reported(activities, factors):
    result = compute_scope2(activities, factors)

    assert {"emissions_location_tco2e", "emissions_market_tco2e"} <= set(result.columns)


def test_unknown_method_raises(activities, factors):
    with pytest.raises(ValueError):
        compute_scope2(activities, factors, method="moyenne")
