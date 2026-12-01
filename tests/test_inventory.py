import pytest

from carbon_cockpit.calculations import build_inventory
from carbon_cockpit.config import FACTORS_FILE, SAMPLE_ACTIVITIES_FILE
from carbon_cockpit.ingestion import load_activities, load_emission_factors
from carbon_cockpit.reporting import emissions_by_category, emissions_by_scope, monthly_emissions


def test_inventory_totals_by_scope(activities, factors):
    inventory = build_inventory(activities, factors)

    totals = emissions_by_scope(inventory)
    assert totals.to_dict() == pytest.approx({1: 6.0, 2: 1.0, 3: 0.03})


def test_scope2_method_changes_total(activities, factors):
    location = emissions_by_scope(build_inventory(activities, factors, "location"))
    market = emissions_by_scope(build_inventory(activities, factors, "market"))

    assert location[2] == pytest.approx(1.0)
    assert market[2] == pytest.approx(0.6)


def test_missing_scope_reported_as_zero(activities, factors):
    inventory = build_inventory(activities[activities["scope"] == 1], factors)

    assert emissions_by_scope(inventory).to_dict() == pytest.approx({1: 6.0, 2: 0.0, 3: 0.0})


def test_monthly_and_category_aggregations(activities, factors):
    inventory = build_inventory(activities, factors)

    monthly = monthly_emissions(inventory)
    assert list(monthly.columns) == [1, 2, 3]
    assert monthly.to_numpy().sum() == pytest.approx(7.03)

    by_category = emissions_by_category(inventory)
    assert by_category["emissions_tco2e"].is_monotonic_decreasing


def test_sample_data_is_consistent_with_factor_table():
    """Les données d'exemple livrées doivent être calculables de bout en bout."""
    inventory = build_inventory(
        load_activities(SAMPLE_ACTIVITIES_FILE), load_emission_factors(FACTORS_FILE)
    )

    assert not inventory.empty
    assert set(inventory["scope"]) == {1, 2, 3}
