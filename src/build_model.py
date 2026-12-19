"""Build the star-schema tables the Power BI semantic model reads.

Reads the raw CSVs in data/ and writes conformed dimension and fact tables to
data/model/. Every technology gets one key in dim_technology, so the same
platform lines up across Stack Overflow, DB-Engines, market-share and revenue
sources even when each source spells its name differently.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = DATA / "model"

# Source spelling -> canonical technology name.
ALIASES = {
    "Amazon (AWS)": "AWS",
    "Microsoft (Azure)": "Microsoft Azure",
    "Apache Cassandra": "Cassandra",
    "Amazon DynamoDB": "DynamoDB",
    "Google BigQuery": "BigQuery",
    "Databricks SQL": "Databricks",
    "Clickhouse": "ClickHouse",
    "Cockroachdb": "CockroachDB",
    "Couch DB": "CouchDB",
}

DATA_PLATFORMS = {"Databricks", "Snowflake", "Microsoft Fabric", "BigQuery", "Amazon Redshift"}

VENDORS = {
    "AWS": "Amazon", "DynamoDB": "Amazon", "Amazon Redshift": "Amazon",
    "Microsoft Azure": "Microsoft", "Microsoft SQL Server": "Microsoft",
    "Microsoft Azure SQL Database": "Microsoft", "Microsoft Access": "Microsoft",
    "Microsoft Fabric": "Microsoft", "Cosmos DB": "Microsoft",
    "Google Cloud": "Google", "BigQuery": "Google", "Cloud Firestore": "Google",
    "Firebase": "Google", "Firebase Realtime Database": "Google",
    "Oracle": "Oracle", "MySQL": "Oracle", "Oracle Cloud": "Oracle",
    "IBM Db2": "IBM", "IBM Cloud": "IBM",
    "Alibaba Cloud": "Alibaba", "Akamai (Linode)": "Akamai",
}


def canon(name: str) -> str:
    name = str(name).strip()
    return ALIASES.get(name, name)


def quarter_end(label: str) -> pd.Timestamp:
    """'Q3 2025' -> 2025-09-30."""
    q, year = label.split()
    return pd.Period(f"{year}{q}", freq="Q").end_time.normalize()


def build():
    OUT.mkdir(exist_ok=True)

    # ---------- raw sources, reshaped to long format ----------
    survey = pd.read_csv(DATA / "so_survey_usage.csv")
    survey["technology"] = survey["technology"].map(canon)
    survey["date"] = pd.to_datetime(survey["year"].astype(str) + "-01-01")
    survey["source_category"] = survey["category"].map({"database": "Database", "cloud": "Cloud platform"})

    ranking = pd.read_csv(DATA / "dbengines_monthly.csv")
    ranking["technology"] = ranking["system"].map(canon)
    ranking["date"] = pd.to_datetime(ranking["month"] + "-01")

    history = pd.read_csv(DATA / "dbengines_history_big4.csv").melt(
        id_vars="year", var_name="technology", value_name="score")
    history["technology"] = history["technology"].map(canon)
    history["date"] = pd.to_datetime(history["year"].astype(str) + "-11-01")  # November snapshots

    share = pd.read_csv(DATA / "cloud_market_share.csv").melt(
        id_vars="provider", var_name="period", value_name="share_pct")
    share["technology"] = share["provider"].map(canon)
    share["date"] = share["period"].map(
        lambda p: quarter_end(f"Q3 {p.split('_')[1]}"))

    spend = pd.read_csv(DATA / "cloud_market_size.csv")
    spend["date"] = spend["quarter"].map(quarter_end)

    revenue = pd.read_csv(DATA / "lakehouse_revenue_runrate.csv")
    revenue["technology"] = revenue["company"].map(canon)
    revenue["date"] = pd.to_datetime(revenue["period_end"])

    customers = pd.read_csv(DATA / "fabric_paid_customers.csv")
    customers["technology"] = "Microsoft Fabric"
    customers["date"] = pd.to_datetime(customers["quarter_end"])

    # ---------- dim_technology ----------
    names = pd.concat([
        survey[["technology", "source_category"]],
        ranking[["technology"]].assign(source_category="Database"),
        history[["technology"]].assign(source_category="Database"),
        share[["technology"]].assign(source_category="Cloud platform"),
        revenue[["technology"]].assign(source_category="Data platform"),
        customers[["technology"]].assign(source_category="Data platform"),
    ]).drop_duplicates("technology")
    dim = names.sort_values("technology").reset_index(drop=True)
    dim["category"] = dim.apply(
        lambda r: "Data platform" if r.technology in DATA_PLATFORMS else r.source_category, axis=1)
    dim["vendor"] = dim["technology"].map(VENDORS).fillna(dim["technology"])
    dim["is_microsoft"] = (dim["vendor"] == "Microsoft").map({True: "Yes", False: "No"})
    dim.insert(0, "technology_key", range(1, len(dim) + 1))
    dim = dim[["technology_key", "technology", "category", "vendor", "is_microsoft"]]
    key = dict(zip(dim.technology, dim.technology_key))

    def keyed(df, cols):
        out = df.assign(technology_key=df["technology"].map(key))
        out["date"] = pd.to_datetime(out["date"]).dt.strftime("%Y-%m-%d")
        return out[["date", "technology_key", *cols]]

    tables = {
        "dim_technology": dim,
        "fact_survey_usage": keyed(survey.rename(columns={"source_category": "survey_question"}),
                                   ["survey_question", "pct_used", "respondents"]),
        "fact_db_ranking": keyed(ranking, ["rank", "score"]),
        "fact_db_history": keyed(history, ["score"]),
        "fact_cloud_share": keyed(share, ["share_pct"]),
        "fact_platform_revenue": keyed(revenue.rename(columns={"annualized_revenue_usd_billions": "run_rate_usd_b"}),
                                       ["run_rate_usd_b", "basis"]),
        "fact_fabric_customers": keyed(customers, ["fiscal_quarter", "paid_customers"]),
        "fact_cloud_spend": spend.assign(date=spend["date"].dt.strftime("%Y-%m-%d"))
                                 .rename(columns={"spend_usd_billions": "spend_usd_b"})[["date", "spend_usd_b"]],
    }
    for name, df in tables.items():
        df.to_csv(OUT / f"{name}.csv", index=False)
    return tables


if __name__ == "__main__":
    for name, df in build().items():
        print(f"{name}: {len(df)} rows")
