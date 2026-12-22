# AnalyticsPort Power BI project

A Power BI version of AnalyticsPort, saved as a **Power BI Project (PBIP)**. The semantic model is stored as plain-text TMDL, so every table, relationship and DAX measure is readable and version-controlled in this repo.

It answers the same question as the charts in the main README, which data platforms and tools are in the lead, but in a model you can slice, filter and drill into.

## How the data flows

```mermaid
flowchart LR
    A[Public sources<br/>Stack Overflow, DB-Engines,<br/>market and earnings data] --> B[GitHub Actions<br/>monthly refresh]
    B --> C[data/*.csv<br/>raw files]
    C --> D[src/build_model.py<br/>star schema + tests]
    D --> E[data/model/*.csv<br/>dimension and fact tables]
    E --> F[Power BI semantic model<br/>TMDL, DAX measures]
    F --> G[Report]
```

Power BI reads the modeled tables straight from this repo's `data/model/` folder over HTTPS. When the monthly GitHub Action refreshes the data, a refresh in Power BI picks it up. There is no file to copy and no gateway to configure.

## The model

```mermaid
erDiagram
    dim_technology ||--o{ fact_survey_usage : technology_key
    dim_technology ||--o{ fact_db_ranking : technology_key
    dim_technology ||--o{ fact_db_history : technology_key
    dim_technology ||--o{ fact_cloud_share : technology_key
    dim_technology ||--o{ fact_platform_revenue : technology_key
    dim_technology ||--o{ fact_fabric_customers : technology_key
    dim_date ||--o{ fact_survey_usage : date
    dim_date ||--o{ fact_db_ranking : date
    dim_date ||--o{ fact_db_history : date
    dim_date ||--o{ fact_cloud_share : date
    dim_date ||--o{ fact_cloud_spend : date
    dim_date ||--o{ fact_platform_revenue : date
    dim_date ||--o{ fact_fabric_customers : date
```

| Table | Grain | What it holds |
|---|---|---|
| `dim_technology` | one row per technology | Name, category (Database, Cloud platform, Data platform), vendor, Microsoft flag |
| `dim_date` | one row per day | Calculated in DAX; marked as the date table |
| `fact_survey_usage` | year × technology × survey question | Stack Overflow "used in the past year" % and respondent count |
| `fact_db_ranking` | month × technology | DB-Engines top 20 rank and score, appended monthly |
| `fact_db_history` | year × technology | November DB-Engines scores for Oracle, MySQL, SQL Server and PostgreSQL since 2012 |
| `fact_cloud_share` | quarter × provider | Cloud infrastructure market share |
| `fact_cloud_spend` | quarter | Total cloud infrastructure spend |
| `fact_platform_revenue` | report date × company | Annualized revenue run-rate for Databricks, Snowflake and Microsoft Fabric |
| `fact_fabric_customers` | quarter | Microsoft Fabric paid customers |

**Conforming names across sources.** Each source spells platforms differently: "Amazon (AWS)" vs "AWS", "Databricks SQL" vs "Databricks", "Apache Cassandra" vs "Cassandra". `src/build_model.py` maps them all to one key in `dim_technology`, so a single slicer filters every fact table. A test in `tests/test_data.py` fails the refresh if any fact row has no matching technology or if a fact table has duplicate rows at its grain.

## Measures

| Folder | Measures |
|---|---|
| Stack Overflow survey | Survey Usage %, Survey Usage % (Latest), Survey Usage Change (pts), Survey Rank (Latest), Survey Leader, Latest Survey Year |
| DB-Engines | DB-Engines Score, DB-Engines Score (Latest), DB-Engines Rank (Latest), DB-Engines Score (History), DB-Engines Score YoY %, Latest Ranking Month |
| Cloud market | Cloud Share %, Cloud Share % (Latest), Cloud Share Change (pts), Cloud Spend ($B), Cloud Spend YoY % |
| Data platforms | Revenue Run-Rate ($B), Revenue Run-Rate ($B, Latest), Revenue Leader |
| Microsoft Fabric | Fabric Paid Customers, Fabric Paid Customers (Latest), Fabric Customer Growth YoY % |

The "(Latest)" measures find the most recent period in their own fact table, so cards and rankings stay current after every refresh without editing the report.

## Open it

1. Install [Power BI Desktop](https://www.microsoft.com/power-platform/products/power-bi/desktop) (Windows).
2. Clone or download this repo and open `powerbi/AnalyticsPort.pbip`.
3. Click **Refresh**. If asked how to connect to `raw.githubusercontent.com`, choose **Anonymous**.

## Theme

The report uses a **LaymondAraña** theme: a black page with white visuals and red accents. In Power BI Desktop, go to **View → Themes → Browse for themes** and pick `LaymondArana.theme.json` from this folder. Then add `laymondarana-logo.png` to the top-left corner of each page with **Insert → Image**.

## Report pages

| Page | Visuals |
|---|---|
| **Who's leading** | Cards: Survey Leader (filtered to Database), Survey Leader (filtered to Cloud platform), Revenue Leader, Fabric Paid Customers (Latest). Bar chart: Survey Usage % (Latest) by technology, top 10, with a category slicer. |
| **Databases** | Bar chart: DB-Engines Score (Latest) by technology. Line chart: DB-Engines Score (History) by year for the big four. Table: technology, DB-Engines Rank (Latest), DB-Engines Score (Latest), Survey Usage % (Latest), Survey Usage Change (pts). |
| **Cloud & data platforms** | Bar chart: Cloud Share % (Latest) by provider, with Cloud Share Change (pts) in the tooltip. Column chart: Cloud Spend ($B) by quarter. Line chart: Revenue Run-Rate ($B) by date and technology. Column chart: Fabric Paid Customers by fiscal quarter. |

See [`../data/SOURCES.md`](../data/SOURCES.md) for where every number comes from and its caveats.
