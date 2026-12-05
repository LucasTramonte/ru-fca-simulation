"""Integrity checks on the transcribed data and on the scenario registry.

Run with `make test` (or `python -m pytest`). They read the committed CSVs, so they
also act as a regression guard: if a script change alters the data, a number here moves.
"""
import importlib.util
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
PLANNING = ROOT / "kitchen-production-planning"
BASE = PLANNING / "data" / "base"

# The restaurant data is restricted and not published (see DATA_NOTICE.md): on a fresh clone the
# data tests are skipped and only the data-independent tests run.
requires_data = pytest.mark.skipif(not (BASE / "lunch.csv").exists(), reason="restricted data folder not present")


@pytest.fixture(scope="module")
def production():
    return pd.read_csv(BASE / "production_with_families.csv")


@requires_data
def test_daily_meals_totals_add_up():
    d = pd.read_csv(BASE / "daily_meals.csv")
    assert (d[["almoco", "jantar", "ceia", "cafe"]].sum(axis=1) == d["total_dia"]).all()
    assert d["data"].is_unique


@pytest.mark.parametrize("name,rows", [("lunch", 441), ("dinner", 365)])
@requires_data
def test_transcription_row_counts(name, rows):
    assert len(pd.read_csv(BASE / f"{name}.csv")) == rows


@requires_data
def test_valid_row_funnel(production):
    valid = production[production["valido"]].groupby("refeicao").size()
    assert valid["almoco"] == 362
    assert valid["jantar"] == 329


@requires_data
def test_valid_rows_have_leftover_not_above_produced(production):
    v = production[production["valido"]]
    assert (v["sobra_limpa_kg"] <= v["qtd_produzida_kg"]).all()


@requires_data
def test_flagged_rows_are_excluded(production):
    flagged = production[production["sobra_maior_que_prod"]]
    assert len(flagged) == 38
    assert not flagged["valido"].any()


@requires_data
def test_weighted_leftover_summary():
    s = pd.read_csv(PLANNING / "data" / "tables" / "leftover" / "kpis_leftover_summary.csv").set_index("refeicao")
    assert s.loc["almoco", "sobra_pct_ponderada"] == pytest.approx(13.1, abs=0.05)
    assert s.loc["jantar", "sobra_pct_ponderada"] == pytest.approx(19.2, abs=0.05)


@requires_data
def test_station_capacity_shows_station2_bottleneck():
    c = pd.read_csv(PLANNING / "data" / "tables" / "buffet" / "station_capacity_measurements.csv").set_index("cenario")
    assert c.iloc[1]["cap_h"] < c.iloc[0]["cap_h"]  # current station 2 < station 1
    assert c.iloc[2]["cap_h"] == pytest.approx(2 * c.iloc[1]["cap_h"], rel=0.01)  # duplication doubles it


def _load_dashboards():
    spec = importlib.util.spec_from_file_location("make_dashboards_en", ROOT / "kitchen-production-planning/simulation-results" / "make_dashboards_en.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.SCEN


def test_scenario_throughput_is_constant_work_over_makespan():
    """Throughput x makespan is the same 37,200 (620 meals x 60) in every scenario."""
    for key, d in _load_dashboards().items():
        assert d["thr"] * d["M"] / 60 == pytest.approx(37200, rel=0.005), key


def test_scenario_makespans_match_documented_results():
    s = _load_dashboards()
    base = s["C00_base_initial_version"]["M"]
    assert s["C03a_no_setup"]["M"] == pytest.approx(base * (1 - 0.087), abs=0.5)
    assert s["C04_no_setup_beans_before_rice"]["M"] == pytest.approx(base * (1 - 0.181), abs=0.5)
    assert s["C05_protein_process_minus50"]["M"] == pytest.approx(base * (1 - 0.037), abs=0.5)


def test_scripts_compile():
    for script in sorted((PLANNING / "scripts").glob("*.py")):
        compile(script.read_text(encoding="utf-8"), str(script), "exec")
