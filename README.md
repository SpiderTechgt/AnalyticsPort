# AnalyticsPort: The Data Platform Landscape, 2025–2026

A small, reproducible analytics project that compares the **top data platforms** (databases, cloud providers and lakehouse/warehouse vendors) using three kinds of evidence:

| Lens | What it measures | Source |
|---|---|---|
| **Developer usage** | Share of developers who used a platform in the past year | Stack Overflow Developer Survey 2025 |
| **Popularity momentum** | Search, job-posting, Q&A and social signals | DB-Engines Ranking (Redgate), Nov 2025 → Nov 2026 |
| **Market spend** | Enterprise cloud infrastructure spend and vendor revenue | Synergy Research Group; Databricks, Snowflake & Microsoft reporting |

No single lens tells the whole story. Looking at all three side by side is the point of the project.

---

## Key findings

1. **PostgreSQL leads developer usage.** 55.6% of developers used it in the past year, 15 points ahead of MySQL. On DB-Engines it is now within 4 points of SQL Server for third place.
2. **Legacy leaders are losing popularity momentum.** Oracle dropped 144 DB-Engines points in a year, MySQL dropped 43 and SQL Server dropped 25. Their installed base isn't shrinking that fast, but the attention is moving elsewhere.
3. **Lakehouse platforms are the fastest risers.** Databricks (+45) and Snowflake (+20) gained more DB-Engines points than any systems except PostgreSQL.
4. **Databricks has passed Snowflake on annualized revenue.** Its run-rate is about $7.0B, growing more than 80%. Snowflake is at about $6.7B (quarterly product revenue × 4), growing 45%.
5. **Microsoft Fabric is the fastest-scaling newcomer.** About two years after general availability it passed a $2B revenue run-rate (Dec 2025, up 60% YoY) and grew from 19,000+ to 40,000+ paid customers between Dec 2024 and Jun 2026.
6. **The cloud market is growing fast and becoming less concentrated at the top.** Spend reached about $168B in Q3 2026, up 55% year over year. AWS still leads at 26% but is down from 29%, while Google Cloud rose from 13% to 16%.

---

## Charts

### 1. Developer database usage
![Top databases by developer usage](charts/01_so2025_databases.png)

### 2. Developer cloud platform usage
![Cloud platforms by developer usage](charts/02_so2025_cloud_platforms.png)

### 3. Who gained and lost popularity in the last year
![DB-Engines year-over-year change](charts/03_dbengines_yoy_change.png)

### 4. Fifteen years of the "big four" relational databases
![DB-Engines big four history](charts/04_dbengines_big4_history.png)

### 5. Cloud infrastructure market share
![Cloud market share Q3 2025 vs Q3 2026](charts/05_cloud_market_share.png)

### 6. Databricks vs Snowflake vs Microsoft Fabric
![Databricks, Snowflake and Microsoft Fabric annualized revenue](charts/06_databricks_vs_snowflake.png)

### 7. Microsoft Fabric adoption
![Microsoft Fabric paid customers](charts/07_fabric_paid_customers.png)

---

## Project structure

```
AnalyticsPort/
├── data/                 # Tidy CSVs, one per source table, plus SOURCES.md
├── src/build_charts.py   # Reads /data, writes every chart in /charts
├── charts/               # Generated PNGs (committed so they render on GitHub)
├── requirements.txt
└── README.md
```

## Reproduce it

```bash
git clone https://github.com/SpiderTechgt/AnalyticsPort.git
cd AnalyticsPort
pip install -r requirements.txt
python src/build_charts.py
```

To refresh the analysis, update the CSVs in `data/` (for example when the next DB-Engines month or Synergy quarter comes out) and run the script again.

## Method notes & caveats

- **Different metrics answer different questions.** Survey usage tells you about developer reach, DB-Engines scores track popularity momentum, and revenue reflects enterprise spend. Each is shown on its own chart, and no chart has a second y-axis.
- **Survey bias:** Stack Overflow respondents lean toward individual developers, so enterprise analytics platforms (Snowflake, Databricks, Redshift) show low usage there despite large revenue.
- **Microsoft Fabric** doesn't appear in the Stack Overflow survey or as its own DB-Engines entry, and Microsoft reports its revenue only occasionally. That's why it has a single revenue point and its own adoption chart.
- **Revenue comparability:** Databricks is private, and its run-rate is self-reported and unaudited. Snowflake's figure is derived from audited quarterly product revenue. Treat the comparison as directional.
- **Color:** the charts use one fixed, colorblind-checked palette. Every bar is labeled with its value and every line is labeled at its end, so no chart relies on color alone.

Full source links are in [`data/SOURCES.md`](data/SOURCES.md).

## Tools

Python · pandas · matplotlib

## Author

**Antonio**, Business Intelligence Director (Power BI, Microsoft Fabric, Power Platform), Houston, TX.
