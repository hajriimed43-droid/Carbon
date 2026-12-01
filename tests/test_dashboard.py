from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "src" / "carbon_cockpit" / "dashboard" / "app.py"


def test_dashboard_runs_on_sample_data():
    app = AppTest.from_file(str(APP), default_timeout=60).run()

    assert not app.exception
    assert len(app.metric) == 4  # total + 3 scopes


def test_dashboard_all_years_and_market_based():
    app = AppTest.from_file(str(APP), default_timeout=60).run()
    app.selectbox[0].select("Toutes").run()
    app.sidebar.radio[0].set_value("Market-based").run()

    assert not app.exception
    assert not app.metric[0].delta  # pas de comparaison N-1 sur toutes les années
