# AnalyticsPort: The Data Platform Landscape, 2023–2026

[![Refresh data and charts](https://github.com/SpiderTechgt/AnalyticsPort/actions/workflows/refresh-data.yml/badge.svg)](https://github.com/SpiderTechgt/AnalyticsPort/actions/workflows/refresh-data.yml)

An automated, tested analytics project that compares the **top data platforms** (databases, cloud providers and lakehouse/warehouse vendors) using three kinds of evidence:

| Lens | What it measures | Source | Updated |
|---|---|---|---|
| **Developer usage** | Share of developers who used a platform in the past year | Stack Overflow Developer Survey, 2023–2026 | Automatically, when a new survey is published |
| **Popularity momentum** | Search, job-posting, Q&A and social signals | DB-Engines Ranking (Redgate) | Automatically, every month |
| **Market spend** | Cloud infrastructure spend and vendor revenue | Synergy Research Group; Databricks, Snowflake & Microsoft reporting | By hand, from quarterly earnings |

No single lens tells the whole story. Looking at all three side by side is the point of the project.

---

## Key findings

1. **PostgreSQL leads developer usage.** 57.9% of developers in the 2026 survey used it, up from 45.6% in 2023 and 16 points ahead of SQLite. On DB-Engines it is now within 1 point of SQL Server for third place (Dec 2026).
2. **MySQL is slipping with developers.** It held steady around 40–41% from 2023 to 2025, then fell to 35.1% in 2026, dropping from second place to third.
3. **Legacy leaders are losing popularity momentum.** Between Nov 2025 and Nov 2026, Oracle dropped 144 DB-Engines points, MySQL 43 and SQL Server 25.
4. **Lakehouse platforms are the fastest risers.** Databricks (+45) and Snowflake (+20) gained more DB-Engines points than any systems except PostgreSQL.
5. **Databricks has passed Snowflake on annualized revenue.** Its run-rate is about $7.0B, growing more than 80%. Snowflake is at about $6.7B (quarterly product revenue × 4), growing 45%.
6. **Microsoft Fabric is the fastest-scaling newcomer.** About two years after general availability it passed a $2B revenue run-rate (Dec 2025, up 60% YoY) and grew from 19,000+ to 40,000+ paid customers between Dec 2024 and Jun 2026.
7. **The cloud market is growing fast and becoming less concentrated at the top.** Spend reached about $168B in Q3 2026, up 55% year over year. AWS still leads at 26% but is down from 29%, while Google Cloud rose from 13% to 16%.

---

## How the automation works

```
           ┌────────────────────────────────────────────────────────────┐
 Monthly   │  GitHub Actions: .github/workflows/refresh-data.yml        │
 schedule ─┤                                                            │
 or push   │  1. fetch_stackoverflow.py  → data/so_survey_usage.csv     │
           │  2. fetch_dbengines.py      → data/dbengines_monthly.csv   │
           │  3. build_model.py          → data/model/*.csv (star schema)│
           │  4. pytest                  (data checks; stops on failure)│
           │  5. build_charts.py         → charts/*.png                 │
           │  6. commit + push, only if anything changed                │
           └────────────────────────────────────────────────────────────┘
```

- **Runs** on the 3rd of every month (after DB-Engines publishes), on every push that changes data, code or tests, and on demand from the Actions tab.
- **Stack Overflow:** reads the official summarized results that Stack Overflow publishes in its [StackExchange/Survey](https://github.com/StackExchange/Survey) repo. It handles both the 2023–2025 and the 2026 file layouts. A new survey year is picked up automatically once it's published.
- **DB-Engines:** stores one top-20 snapshot per month, so the history builds up over time. The script finds the table's columns by their headers, so layout changes are less likely to break it. DB-Engines' server doesn't send its full certificate chain, so the script fetches the missing certificates itself and still verifies the connection fully.
- **Checks before charts:** `pytest` confirms value ranges and checks for duplicates and broken schemas. It also checks that the pipeline reproduces Stack Overflow's published 2025 figures exactly (PostgreSQL 55.6%, AWS 43.3%). If any check fails, nothing is committed.
- **Star schema for Power BI:** `build_model.py` reshapes the raw files into one technology dimension and seven fact tables, mapping each source's spelling of a platform to a single key. Tests fail the refresh if any fact row has no matching technology or duplicates its grain.
- **Fault isolation:** if DB-Engines changes its page, that step logs a warning and the rest of the refresh still runs.

---

## Charts

### 1. Developer database usage (latest survey)
![Top databases by developer usage](charts/01_so_databases.png)

### 2. Developer cloud platform usage (latest survey)
![Cloud platforms by developer usage](charts/02_so_cloud_platforms.png)

### 3. How developer database usage has shifted, 2023–2026
![Database usage trend](charts/08_so_database_trend.png)

### 4. DB-Engines ranking, latest month
![DB-Engines latest top 15](charts/09_dbengines_latest.png)

### 5. Who gained and lost popularity over the past year
![DB-Engines year-over-year change](charts/03_dbengines_yoy_change.png)

### 6. Fifteen years of the "big four" relational databases
![DB-Engines big four history](charts/04_dbengines_big4_history.png)

### 7. Cloud infrastructure market share
![Cloud market share Q3 2025 vs Q3 2026](charts/05_cloud_market_share.png)

### 8. Databricks vs Snowflake vs Microsoft Fabric
![Databricks, Snowflake and Microsoft Fabric annualized revenue](charts/06_lakehouse_revenue.png)

### 9. Microsoft Fabric adoption
![Microsoft Fabric paid customers](charts/07_fabric_paid_customers.png)

---

## Power BI version

The [`powerbi/`](powerbi/) folder holds a Power BI Project (PBIP) built on the same data. Its semantic model is saved as plain-text TMDL: a star schema with a shared technology and date dimension, 23 DAX measures, and a live connection to this repo's `data/model/` tables, so it stays current with every monthly refresh. See [`powerbi/README.md`](powerbi/README.md) for the model diagram, measures and how to open it.

## Project structure

```
AnalyticsPort/
├── .github/workflows/refresh-data.yml   # Scheduled pipeline
├── src/
│   ├── fetch_stackoverflow.py           # Survey results, all years
│   ├── fetch_dbengines.py               # Monthly DB-Engines snapshot
│   ├── build_model.py                   # Star-schema tables for Power BI
│   └── build_charts.py                  # Reads /data, writes /charts
├── tests/test_data.py                   # Data checks + parser unit tests
├── data/                                # Tidy CSVs + SOURCES.md
│   └── model/                           # Dimension and fact tables
├── powerbi/                             # Power BI Project (TMDL model)
└── charts/                              # Generated PNGs
```

## Run it yourself

```bash
git clone https://github.com/SpiderTechgt/AnalyticsPort.git
cd AnalyticsPort
pip install -r requirements.txt
python src/fetch_stackoverflow.py
python src/fetch_dbengines.py
python src/build_model.py
pytest -q
python src/build_charts.py
```

## Method notes & caveats

- **Different metrics answer different questions.** Survey usage tells you about developer reach, DB-Engines scores track popularity momentum, and revenue reflects enterprise spend. Each is shown on its own chart, and no chart has a second y-axis.
- **Survey bias:** Stack Overflow respondents lean toward individual developers, so enterprise analytics platforms (Snowflake, Databricks, Redshift) show low usage there despite large revenue. The 2026 survey also had far fewer respondents to these questions: about 12,000, compared with about 26,000 in 2025.
- **Cloud question:** the survey's platform question also lists dev tools (Docker, npm, Terraform). The pipeline keeps cloud providers only, so the years stay comparable.
- **Microsoft Fabric** doesn't appear in the Stack Overflow survey or as its own DB-Engines entry, and Microsoft reports its revenue only occasionally. That's why it has a single revenue point and its own adoption chart.
- **Revenue comparability:** Databricks is private, and its run-rate is self-reported and unaudited. Snowflake's figure is derived from audited quarterly product revenue. Treat the comparison as directional.
- **Color:** the charts use one fixed, colorblind-checked palette. Every bar is labeled with its value and every line is labeled at its end, so no chart relies on color alone.

Full source links are in [`data/SOURCES.md`](data/SOURCES.md).

## Tools

Python · pandas · matplotlib · pytest · GitHub Actions · Power BI · DAX · TMDL

## Author

**Anthony Laymond Jr.**, Business Intelligence Developer · Power BI, Microsoft Fabric (DP-600), Power Platform · Houston, TX.
