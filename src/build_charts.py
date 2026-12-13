"""Build every chart in /charts from the CSVs in /data.

Run from the repo root:  python src/build_charts.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "charts"
OUT.mkdir(exist_ok=True)

# Palette: one validated categorical order, used in fixed slot order.
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
RED, GRAY = "#ec4647", "#9c9c9c"
TEXT, TEXT_2, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "figure.dpi": 150,
    "font.size": 10,
    "axes.edgecolor": GRID,
    "axes.labelcolor": TEXT_2,
    "axes.titlecolor": TEXT,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.color": TEXT_2,
    "ytick.color": TEXT,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
})


def finish(fig, ax, name, subtitle, source):
    ax.text(0, 1.02, subtitle, transform=ax.transAxes, color=TEXT_2, fontsize=9.5, va="bottom")
    fig.text(0.01, 0.01, f"Source: {source}", color=TEXT_2, fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / name, facecolor="white")
    plt.close(fig)
    print("wrote", name)


def hbar(df, label_col, value_col, title, subtitle, source, name, highlight=()):
    df = df.sort_values(value_col)
    fig, ax = plt.subplots(figsize=(8, 0.36 * len(df) + 1.4))
    colors = [ORANGE if l in highlight else BLUE for l in df[label_col]]
    ax.barh(df[label_col], df[value_col], color=colors, height=0.68)
    for y, v in enumerate(df[value_col]):
        ax.text(v + df[value_col].max() * 0.01, y, f"{v:.1f}%", va="center", fontsize=8.5, color=TEXT)
    ax.set_xlim(0, df[value_col].max() * 1.12)
    ax.xaxis.grid(True)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("% of respondents who used it in the past year")
    ax.set_title(title, pad=22)
    finish(fig, ax, name, subtitle, source)


def so_latest(category, seed_file, seed_col, label_col):
    """Latest survey year from the automated pipeline, else the hand-entered 2025 seed."""
    auto = DATA / "so_survey_usage.csv"
    if auto.exists():
        df = pd.read_csv(auto)
        df = df[df["category"] == category]
        if len(df):
            year = int(df["year"].max())
            df = df[df["year"] == year].rename(columns={"technology": label_col, "pct_used": seed_col})
            return df[[label_col, seed_col]], year
    return pd.read_csv(DATA / seed_file), 2025


def chart_so_databases():
    df, year = so_latest("database", "so2025_databases.csv", "pct_used_past_year", "database")
    df = df.nlargest(15, "pct_used_past_year")
    top, second = df.iloc[0], df.iloc[1]
    gap = top["pct_used_past_year"] - second["pct_used_past_year"]
    hbar(df, "database", "pct_used_past_year",
         f"{top['database']} leads developer database usage by {gap:.0f} points",
         f"Top 15 databases, Stack Overflow Developer Survey {year} (all respondents)",
         f"Stack Overflow Developer Survey {year}", "01_so_databases.png",
         highlight=(top["database"],))


def chart_so_cloud():
    df, year = so_latest("cloud", "so2025_cloud_platforms.csv", "pct_used_past_year", "platform")
    df = df.nlargest(13, "pct_used_past_year")
    top = df.iloc[0]["platform"]
    hbar(df, "platform", "pct_used_past_year",
         f"{top} leads developer cloud usage by a wide margin",
         f"Cloud platforms used in the past year, Stack Overflow Developer Survey {year}",
         f"Stack Overflow Developer Survey {year}", "02_so_cloud_platforms.png",
         highlight=(top,))


def chart_dbengines_change():
    df = pd.read_csv(DATA / "dbengines_nov2026.csv")
    df["change"] = df["score_nov_2026"] - df["score_nov_2025"]
    df = df.sort_values("change")
    fig, ax = plt.subplots(figsize=(8, 5.4))
    colors = [BLUE if c > 0 else RED for c in df["change"]]
    ax.barh(df["system"], df["change"], color=colors, height=0.68)
    for y, v in enumerate(df["change"]):
        ax.text(v + (4 if v > 0 else -4), y, f"{v:+.1f}", va="center",
                ha="left" if v > 0 else "right", fontsize=8.5, color=TEXT)
    ax.axvline(0, color=TEXT_2, linewidth=0.8)
    ax.set_xlim(df["change"].min() * 1.25, df["change"].max() * 1.6)
    ax.xaxis.grid(True)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Change in DB-Engines popularity score, Nov 2025 → Nov 2026")
    ax.set_title("Databricks, PostgreSQL and Snowflake gained; Oracle fell most", pad=22)
    finish(fig, ax, "03_dbengines_yoy_change.png",
           "Top 12 systems by DB-Engines score (blue = gain, red = loss)",
           "DB-Engines Ranking (Redgate), November 2025 and 2026")


def chart_dbengines_history():
    df = pd.read_csv(DATA / "dbengines_history_big4.csv")
    fig, ax = plt.subplots(figsize=(9, 5.2))
    for col, color in zip(["Oracle", "MySQL", "Microsoft SQL Server", "PostgreSQL"],
                          [BLUE, ORANGE, AQUA, YELLOW]):
        ax.plot(df["year"], df[col], color=color, linewidth=2)
        ax.scatter(df["year"].iloc[-1], df[col].iloc[-1], color=color, s=28, zorder=3)
        nudge = {"Microsoft SQL Server": 22, "PostgreSQL": -22}.get(col, 0)
        ax.text(df["year"].iloc[-1] + 0.3, df[col].iloc[-1] + nudge, f"{col}  {df[col].iloc[-1]:,.0f}",
                va="center", fontsize=9, color=TEXT)
    ax.set_xlim(2012, 2029.5)
    ax.set_xticks(range(2012, 2027, 2))
    ax.set_ylim(0, 1700)
    ax.yaxis.grid(True)
    ax.set_axisbelow(True)
    ax.set_ylabel("DB-Engines score (November)")
    ax.set_title("The 'big four' are converging as PostgreSQL climbs", pad=22)
    finish(fig, ax, "04_dbengines_big4_history.png",
           "DB-Engines popularity score each November, 2012–2026",
           "DB-Engines Ranking (Redgate)")


def chart_cloud_share():
    df = pd.read_csv(DATA / "cloud_market_share.csv")
    size = pd.read_csv(DATA / "cloud_market_size.csv").set_index("quarter")["spend_usd_billions"]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    x = range(len(df))
    w = 0.36
    ax.bar([i - w / 2 - 0.01 for i in x], df["q3_2025_share_pct"], w, color=GRAY,
           label=f"Q3 2025 (market ${size['Q3 2025']:.0f}B)")
    ax.bar([i + w / 2 + 0.01 for i in x], df["q3_2026_share_pct"], w, color=BLUE,
           label=f"Q3 2026 (market ${size['Q3 2026']:.0f}B)")
    for i, (a, b) in enumerate(zip(df["q3_2025_share_pct"], df["q3_2026_share_pct"])):
        ax.text(i - w / 2, a + 0.5, f"{a}%", ha="center", fontsize=9, color=TEXT)
        ax.text(i + w / 2, b + 0.5, f"{b}%", ha="center", fontsize=9, color=TEXT)
    ax.set_xticks(list(x), df["provider"])
    ax.set_ylim(0, 34)
    ax.yaxis.grid(True)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", length=0)
    ax.set_ylabel("Share of cloud infrastructure spend (%)")
    ax.legend(frameon=False, loc="upper right")
    ax.set_title("Google Cloud gained share as cloud spend grew 55% year over year", pad=22)
    finish(fig, ax, "05_cloud_market_share.png",
           "Worldwide enterprise cloud infrastructure services share, Q3 2025 vs Q3 2026",
           "Synergy Research Group / TechInsights")


def chart_lakehouse():
    df = pd.read_csv(DATA / "lakehouse_revenue_runrate.csv", parse_dates=["period_end"])
    fig, ax = plt.subplots(figsize=(9, 5))
    for company, color in [("Databricks", ORANGE), ("Snowflake", BLUE), ("Microsoft Fabric", AQUA)]:
        d = df[df["company"] == company]
        ax.plot(d["period_end"], d["annualized_revenue_usd_billions"], color=color,
                linewidth=2, marker="o", markersize=6)
        last = d.iloc[-1]
        ax.text(last["period_end"] + pd.Timedelta(days=20), last["annualized_revenue_usd_billions"],
                f"{company}  {'>' if company == 'Microsoft Fabric' else ''}${last['annualized_revenue_usd_billions']:.1f}B",
                va="center", fontsize=9.5, color=TEXT)
    ax.set_xlim(pd.Timestamp("2024-04-01"), pd.Timestamp("2027-04-01"))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.set_ylim(0, 8)
    ax.yaxis.grid(True)
    ax.set_axisbelow(True)
    ax.set_ylabel("Annualized revenue (USD billions)")
    ax.set_title("Databricks has overtaken Snowflake; Microsoft Fabric passed $2B", pad=22)
    finish(fig, ax, "06_lakehouse_revenue.png",
           "Databricks & Fabric: company-reported run-rate. Snowflake: quarterly product revenue × 4",
           "Databricks press releases; Snowflake Q3 FY26 & FY27 results; Microsoft FY26 Q2 earnings call")


def chart_fabric_customers():
    df = pd.read_csv(DATA / "fabric_paid_customers.csv", parse_dates=["quarter_end"])
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.bar(df["quarter_end"], df["paid_customers"] / 1000, width=60, color=AQUA)
    for d, v, q in zip(df["quarter_end"], df["paid_customers"], df["fiscal_quarter"]):
        ax.text(d, v / 1000 + 0.8, f"{v/1000:.0f}K+", ha="center", fontsize=9.5, color=TEXT)
    ax.set_xticks(df["quarter_end"], [f"{q}\n{d:%b %Y}" for q, d in zip(df["fiscal_quarter"], df["quarter_end"])])
    ax.set_ylim(0, 46)
    ax.yaxis.grid(True)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", length=0)
    ax.set_ylabel("Paid customers (thousands)")
    ax.set_title("Microsoft Fabric roughly doubled its paid customers in 18 months", pad=22)
    finish(fig, ax, "07_fabric_paid_customers.png",
           "Customer counts Microsoft reported on earnings calls (each is \"over\" the figure shown)",
           "Microsoft earnings calls, FY25 Q2 – FY26 Q4")


def chart_so_database_trend():
    """Usage of the latest year's top 6 databases across every survey year we have."""
    path = DATA / "so_survey_usage.csv"
    if not path.exists():
        return
    df = pd.read_csv(path)
    df = df[df["category"] == "database"]
    years = sorted(df["year"].unique())
    if len(years) < 2:
        return
    top = df[df["year"] == years[-1]].nlargest(6, "pct_used")["technology"].tolist()
    colors = [BLUE, ORANGE, AQUA, YELLOW, "#ee7fac", "#008a17"]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ends = []
    for tech, color in zip(top, colors):
        d = df[df["technology"] == tech].sort_values("year")
        ax.plot(d["year"], d["pct_used"], color=color, linewidth=2, marker="o", markersize=6)
        ends.append([d["pct_used"].iloc[-1], tech, color])
    # Spread end labels so close values don't overlap.
    ends.sort()
    for i in range(1, len(ends)):
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 2.6)
    for y, tech, _ in ends:
        last = df[(df["technology"] == tech) & (df["year"] == years[-1])]["pct_used"].iloc[0]
        ax.text(years[-1] + 0.08, y, f"{tech}  {last:.1f}%", va="center", fontsize=9, color=TEXT)
    ax.set_xticks(years)
    ax.set_xlim(years[0] - 0.2, years[-1] + 0.9)
    ax.set_ylim(0, max(e[0] for e in ends) + 8)
    ax.yaxis.grid(True)
    ax.set_axisbelow(True)
    ax.set_ylabel("% of respondents who used it in the past year")
    ax.set_title("How developer database usage has shifted year to year", pad=22)
    finish(fig, ax, "08_so_database_trend.png",
           f"This year's top 6 databases, Stack Overflow Developer Survey {years[0]}–{years[-1]}",
           "Stack Overflow Developer Survey official results (StackExchange/Survey), collected by src/fetch_stackoverflow.py")


def chart_dbengines_latest():
    path = DATA / "dbengines_monthly.csv"
    if not path.exists():
        return
    df = pd.read_csv(path)
    month = df["month"].max()
    d = df[df["month"] == month].nsmallest(15, "rank").sort_values("score")
    label = pd.Timestamp(month + "-01").strftime("%B %Y")
    fig, ax = plt.subplots(figsize=(8, 6.2))
    ax.barh(d["system"], d["score"], color=BLUE, height=0.68)
    for y, v in enumerate(d["score"]):
        ax.text(v + d["score"].max() * 0.01, y, f"{v:,.0f}", va="center", fontsize=8.5, color=TEXT)
    ax.set_xlim(0, d["score"].max() * 1.12)
    ax.xaxis.grid(True)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("DB-Engines popularity score")
    ax.set_title(f"DB-Engines top 15, {label}", pad=22)
    finish(fig, ax, "09_dbengines_latest.png",
           "Refreshed automatically each month by GitHub Actions",
           "DB-Engines Ranking (Redgate), collected by src/fetch_dbengines.py")


if __name__ == "__main__":
    chart_so_databases()
    chart_so_cloud()
    chart_dbengines_change()
    chart_dbengines_history()
    chart_cloud_share()
    chart_lakehouse()
    chart_fabric_customers()
    chart_so_database_trend()
    chart_dbengines_latest()
