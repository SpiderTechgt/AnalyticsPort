# Data sources

All figures are public. Files marked **auto** are refreshed by the GitHub Actions workflow; the rest were hand-collected on 2026-12-13.

| File | Source |
|---|---|
| `so_survey_usage.csv` (**auto**) | Stack Overflow's official summarized results, `packages/archive/{year}/json/technology.json` in https://github.com/StackExchange/Survey |
| `dbengines_monthly.csv` (**auto**) | DB-Engines Ranking, https://db-engines.com/en/ranking, one top-20 snapshot per month |
| `so2025_databases.csv`, `so2025_cloud_platforms.csv` (fallback if the pipeline hasn't run) | Stack Overflow Developer Survey 2025, Technology section, all respondents, "used in the past year" — https://survey.stackoverflow.co/2025/technology/ |
| `dbengines_nov2026.csv`, `dbengines_history_big4.csv` | DB-Engines Ranking (Redgate), November snapshots, as compiled in "The Database Ladder, 2026-11" — https://www.x-cmd.com/blog/261210-database-ladder/ |
| `cloud_market_share.csv`, `cloud_market_size.csv` | Synergy Research Group / TechInsights — Q3 2026: https://www.techinsights.com/node/61958 ; Q3 2025 & Q3 2024: https://www.techtarget.com/searchcloudcomputing/news/366634757/The-big-three-grab-two-thirds-of-107B-cloud-market-in-Q3 |
| `lakehouse_revenue_runrate.csv` | Databricks press releases & coverage (https://databricks.com/company/newsroom/press-releases/databricks-grows-65-yoy-surpasses-5-4-billion-revenue-run-rate, https://www.saastr.com/databricks-just-crossed-7b-arr-growing-80-a-30-point-acceleration-a-190b-valuation-and-the-margin-bill-for-agents/); Snowflake Q3 FY2027 results (https://quartr.com/events/snowflake-inc-snow-q3-2027_3g5aur0x) |

| `fabric_paid_customers.csv`, Fabric row of `lakehouse_revenue_runrate.csv` | Microsoft earnings call transcripts: FY25 Q2 (https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/TranscriptFY25Q2), FY25 Q3 (https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/TranscriptFY25Q3), FY25 Q4 (https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/TranscriptQandAFY25q4), FY26 Q2 (https://finance.yahoo.com/news/microsoft-q2-earnings-call-highlights-010010532.html), FY26 Q4 (https://futurumgroup.com/insights/microsoft-q4-fy-2026-ai-demand-accelerates-azure-and-enterprise-growth/) |

`data/model/*.csv` (**auto**) are built from the files above by `src/build_model.py` for the Power BI model; they add no new data.

## Caveats
- DB-Engines scores measure *popularity signals* (search, jobs, Q&A, social), not installs or revenue.
- Stack Overflow respondents skew toward individual developers; enterprise platforms (Snowflake, Databricks, Redshift) are under-represented.
- Databricks is private; its run-rate is self-reported and unaudited. Snowflake's is derived here as quarterly product revenue × 4, so the two are directionally comparable, not identical.
- The Databricks $7B point is dated to the end of its fiscal Q2 2027 (approx. July 2026).
- Microsoft reports Fabric figures as "over X"; the CSV stores X. Quarters without a disclosed count are omitted.
