"""Data quality checks. The workflow runs these before it rebuilds or commits charts."""
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "src"))

import fetch_dbengines  # noqa: E402
import fetch_stackoverflow  # noqa: E402


# ---------- checks on the committed datasets ----------

def test_percentages_are_valid():
    for name in ["so2025_databases.csv", "so2025_cloud_platforms.csv"]:
        pct = pd.read_csv(DATA / name)["pct_used_past_year"]
        assert pct.between(0, 100).all(), name


def test_survey_pipeline_output_is_valid():
    path = DATA / "so_survey_usage.csv"
    if not path.exists():
        pytest.skip("pipeline has not run yet")
    df = pd.read_csv(path)
    assert set(df.columns) == {"year", "category", "technology", "pct_used", "respondents"}
    assert df["pct_used"].between(0, 100).all()
    assert not df.duplicated(["year", "category", "technology"]).any()
    assert (df["respondents"] > 1000).all(), "suspiciously few respondents"


def test_cloud_shares_are_plausible():
    df = pd.read_csv(DATA / "cloud_market_share.csv")
    for col in ["q3_2025_share_pct", "q3_2026_share_pct"]:
        assert df[col].between(0, 100).all()
        assert df[col].sum() <= 100


def test_dbengines_monthly_is_valid():
    path = DATA / "dbengines_monthly.csv"
    if not path.exists():
        pytest.skip("no monthly snapshot yet")
    df = pd.read_csv(path)
    assert not df.duplicated(["month", "system"]).any()
    assert (df["score"] > 0).all()
    for _, month in df.groupby("month"):
        assert month["rank"].tolist() == sorted(month["rank"].tolist())


def test_revenue_is_positive_and_dated():
    df = pd.read_csv(DATA / "lakehouse_revenue_runrate.csv", parse_dates=["period_end"])
    assert (df["annualized_revenue_usd_billions"] > 0).all()
    assert df["period_end"].notna().all()


# ---------- unit tests for the fetch scripts, using small fake inputs ----------

def test_survey_parser_old_layout():
    doc = {"Database": {"datasets": {"Database": {"total_respondents": 200, "data": [
        {"response": "PostgreSQL", "percent": 0.5565}, {"response": "Other", "percent": 0.02}]}}},
        "Platform": {"datasets": {"Platform": {"total_respondents": 150, "data": [
            {"response": "Docker", "percent": 0.71}, {"response": "Amazon Web Services (AWS)", "percent": 0.433}]}}}}
    df = fetch_stackoverflow.extract(2025, doc).set_index("technology")
    assert df.loc["PostgreSQL", "pct_used"] == 55.6
    assert "Other" not in df.index and "Docker" not in df.index  # tools filtered out
    assert df.loc["AWS", "respondents"] == 150


def test_survey_parser_new_layout():
    doc = {"Databases": {"meta": {"slices": [{"slice_type": "all", "n": 100}, {"slice_type": "workexp", "n": 40}]},
                         "data": [{"slice": 0, "response": "PostgreSQL", "pct": 0.579},
                                  {"slice": 1, "response": "PostgreSQL", "pct": 0.9}]},
           "CloudPlat": {"meta": {"slices": [{"slice_type": "all", "n": 90}]},
                         "data": [{"slice": 0, "response": "Hetzner Cloud", "pct": 0.05},
                                  {"slice": 0, "response": "npm", "pct": 0.5}]}}
    df = fetch_stackoverflow.extract(2026, doc).set_index("technology")
    assert df.loc["PostgreSQL", "pct_used"] == 57.9  # the "all respondents" slice only
    assert df.loc["Hetzner", "respondents"] == 90
    assert "npm" not in df.index


def test_survey_matches_published_2025_figures():
    """The pipeline must reproduce the numbers Stack Overflow shows on its site."""
    path = DATA / "so_survey_usage.csv"
    if not path.exists():
        pytest.skip("pipeline has not run yet")
    df = pd.read_csv(path).query("year == 2025").set_index(["category", "technology"])["pct_used"]
    assert df[("database", "PostgreSQL")] == 55.6
    assert df[("cloud", "AWS")] == 43.3


def test_dbengines_parser():
    rows = "".join(
        f"<tr><td>{i}</td><td>{i}</td><td>{name}  Detailed vendor-provided information available</td>"
        f"<td>Relational</td><td>{score:.2f}</td><td>{-1.25 * i:+.2f}</td></tr>"
        for i, (name, score) in enumerate(
            [("Oracle", 1096.15), ("MySQL", 823.23)] + [(f"DB{i}", 500 - i * 10.5) for i in range(25)], 1)
    )
    html = ("<table><tr><th>Rank</th><th>Prev</th><th>DBMS</th><th>Model</th><th>Score</th>"
            f"<th>Change</th></tr>{rows}</table>")
    df = fetch_dbengines.parse(html)
    fetch_dbengines.validate(df)
    assert df.iloc[0].tolist() == [1, "Oracle", 1096.15]
    assert len(df) == fetch_dbengines.TOP_N
