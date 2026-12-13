# Data sources

All figures are public and were hand-collected on 2026-12-13. Each CSV maps to one source.

| File | Source |
|---|---|
| `so2025_databases.csv`, `so2025_cloud_platforms.csv` | Stack Overflow Developer Survey 2025, Technology section, all respondents, "used in the past year" — https://survey.stackoverflow.co/2025/technology/ |
| `dbengines_nov2026.csv`, `dbengines_history_big4.csv` | DB-Engines Ranking (Redgate), November snapshots, as compiled in "The Database Ladder, 2026-11" — https://www.x-cmd.com/blog/261210-database-ladder/ |
| `cloud_market_share.csv`, `cloud_market_size.csv` | Synergy Research Group / TechInsights — Q3 2026: https://www.techinsights.com/node/61958 ; Q3 2025 & Q3 2024: https://www.techtarget.com/searchcloudcomputing/news/366634757/The-big-three-grab-two-thirds-of-107B-cloud-market-in-Q3 |
| `lakehouse_revenue_runrate.csv` | Databricks press releases & coverage (https://databricks.com/company/newsroom/press-releases/databricks-grows-65-yoy-surpasses-5-4-billion-revenue-run-rate, https://www.saastr.com/databricks-just-crossed-7b-arr-growing-80-a-30-point-acceleration-a-190b-valuation-and-the-margin-bill-for-agents/); Snowflake Q3 FY2027 results (https://quartr.com/events/snowflake-inc-snow-q3-2027_3g5aur0x) |

## Caveats
- DB-Engines scores measure *popularity signals* (search, jobs, Q&A, social), not installs or revenue.
- Stack Overflow respondents skew toward individual developers; enterprise platforms (Snowflake, Databricks, Redshift) are under-represented.
- Databricks is private; its run-rate is self-reported and unaudited. Snowflake's is derived here as quarterly product revenue × 4, so the two are directionally comparable, not identical.
- The Databricks $7B point is dated to the end of its fiscal Q2 2027 (approx. July 2026).
