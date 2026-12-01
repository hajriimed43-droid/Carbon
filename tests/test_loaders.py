import pytest

from carbon_cockpit.exceptions import DataValidationError
from carbon_cockpit.ingestion import load_activities, load_emission_factors

HEADER = "date,site,scope,categorie,source,quantite,unite\n"


def write(tmp_path, name, content):
    path = tmp_path / name
    path.write_text(content, encoding="utf-8")
    return path


def test_load_activities_parses_types(tmp_path):
    path = write(tmp_path, "a.csv", HEADER + "2025-01-31, Tunis ,3,6,train,120.5,passager.km\n")

    df = load_activities(path)

    assert df.loc[0, "site"] == "Tunis"
    assert df.loc[0, "categorie"] == "6"  # reste du texte, même si numérique
    assert df.loc[0, "quantite"] == 120.5
    assert df["facteur_marche_kgco2e"].isna().all()


def test_missing_column_raises(tmp_path):
    path = write(tmp_path, "a.csv", "date,site,scope\n2025-01-31,Tunis,1\n")

    with pytest.raises(DataValidationError, match="Colonnes manquantes"):
        load_activities(path)


def test_invalid_scope_raises(tmp_path):
    path = write(tmp_path, "a.csv", HEADER + "2025-01-31,Tunis,4,x,gazole,10,L\n")

    with pytest.raises(DataValidationError, match="Scopes invalides"):
        load_activities(path)


def test_non_numeric_quantity_raises(tmp_path):
    path = write(tmp_path, "a.csv", HEADER + "2025-01-31,Tunis,1,combustion_mobile,gazole,abc,L\n")

    with pytest.raises(DataValidationError, match="quantite"):
        load_activities(path)


def test_unsupported_format_raises(tmp_path):
    path = write(tmp_path, "a.txt", HEADER)

    with pytest.raises(DataValidationError, match="Format non supporté"):
        load_activities(path)


def test_duplicate_factor_source_raises(tmp_path):
    path = write(
        tmp_path,
        "f.csv",
        "source,unite,facteur_kgco2e\ngazole,L,2.66\ngazole,L,2.5\n",
    )

    with pytest.raises(DataValidationError, match="double"):
        load_emission_factors(path)
