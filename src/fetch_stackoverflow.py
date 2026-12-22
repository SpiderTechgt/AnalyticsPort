"""Collect Stack Overflow Developer Survey usage results for databases and cloud platforms.

Source: the official summarized results that Stack Overflow publishes in its
public GitHub repo (StackExchange/Survey). These are the exact percentages on
survey.stackoverflow.co: the share of respondents to each question who said
they worked with a technology in the past year.

Output: data/so_survey_usage.csv  (year, category, technology, pct_used, respondents)

Every run re-reads all years, so corrections upstream flow through. The first
year that isn't published yet (HTTP 404) ends the loop, so a new survey is
picked up automatically on the next run after Stack Overflow releases it.

Run from the repo root:  python src/fetch_stackoverflow.py
Offline (tests):         python src/fetch_stackoverflow.py --local PATH_TO_SURVEY_REPO
"""
import json
import sys
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "so_survey_usage.csv"
FIRST_YEAR = 2023
URL = "https://raw.githubusercontent.com/StackExchange/Survey/main/packages/archive/{year}/json/technology.json"
HEADERS = {"User-Agent": "AnalyticsPort/1.0 (+https://github.com/LaymondArana/AnalyticsPort)"}

# Question names change between survey years.
QUESTIONS = {
    "database": ["Database", "Databases"],
    "cloud": ["Platform", "CloudPlat"],
}

# The platform question also covers dev tools (Docker, npm, Terraform...).
# Keep only cloud providers so years stay comparable. Keys are lowercase
# substrings of the survey's labels; values are the display names we use.
CLOUD_PROVIDERS = {
    "amazon web services": "AWS",
    "microsoft azure": "Microsoft Azure",
    "google cloud": "Google Cloud",
    "cloudflare": "Cloudflare",
    "firebase": "Firebase",
    "digital ocean": "DigitalOcean",
    "digitalocean": "DigitalOcean",
    "vercel": "Vercel",
    "netlify": "Netlify",
    "supabase": "Supabase",
    "heroku": "Heroku",
    "railway": "Railway",
    "ibm cloud": "IBM Cloud",
    "oracle cloud": "Oracle Cloud",
    "alibaba cloud": "Alibaba Cloud",
    "hetzner": "Hetzner",
    "ovh": "OVHcloud",
    "linode": "Akamai (Linode)",
    "render": "Render",
    "fly.io": "Fly.io",
    "scaleway": "Scaleway",
    "yandex cloud": "Yandex Cloud",
    "vultr": "Vultr",
}


# Labels whose spelling drifts between years.
NAME_FIXES = {"Dynamodb": "DynamoDB", "Neo4J": "Neo4j", "IBM DB2": "IBM Db2"}


def cloud_name(label: str):
    low = label.lower()
    for key, name in CLOUD_PROVIDERS.items():
        if key in low:
            return name
    return None


def load_year(year: int, local: Path | None = None):
    """Return the year's technology.json as a dict, or None if not published."""
    if local is not None:
        path = local / "packages" / "archive" / str(year) / "json" / "technology.json"
        return json.loads(path.read_text()) if path.exists() else None
    resp = requests.get(URL.format(year=year), headers=HEADERS, timeout=60)
    if resp.status_code == 404:
        return None
    resp.raise_for_status()
    return resp.json()


def all_respondents(question: dict):
    """Return (rows, n) for the 'All Respondents' group, handling both file layouts."""
    if "datasets" in question:  # 2023-2025 layout: the first dataset is All Respondents
        ds = next(iter(question["datasets"].values()))
        return [(r["response"], r["percent"]) for r in ds["data"]], ds["total_respondents"]
    # 2026+ layout: one flat list, tagged with a slice index
    slices = question["meta"]["slices"]
    idx = next(i for i, s in enumerate(slices) if s["slice_type"] == "all")
    rows = [(r["response"], r["pct"]) for r in question["data"] if r["slice"] == idx]
    return rows, slices[idx]["n"]


def extract(year: int, doc: dict) -> pd.DataFrame:
    frames = []
    for category, names in QUESTIONS.items():
        qname = next((n for n in names if n in doc), None)
        if qname is None:
            print(f"{year}: no {category} question found, skipping it")
            continue
        rows, n = all_respondents(doc[qname])
        df = pd.DataFrame(rows, columns=["technology", "share"])
        df = df[df["technology"] != "Other"]
        df["technology"] = df["technology"].replace(NAME_FIXES)
        if category == "cloud":
            df["technology"] = df["technology"].map(cloud_name)
            # Two labels can map to one provider; keep the larger share.
            df = df.dropna().groupby("technology", as_index=False)["share"].max()
        df["pct_used"] = (df["share"] * 100).round(1)
        df.insert(0, "category", category)
        df.insert(0, "year", year)
        df["respondents"] = n
        frames.append(df.drop(columns="share"))
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def main(local: Path | None = None):
    frames, year = [], FIRST_YEAR
    while (doc := load_year(year, local)) is not None:
        df = extract(year, doc)
        print(f"{year}: {len(df)} rows")
        frames.append(df)
        year += 1
    print(f"{year}: not published yet")
    if not frames:
        raise SystemExit("no survey years found; leaving the existing file untouched")
    out = pd.concat(frames, ignore_index=True)
    out = out.sort_values(["year", "category", "pct_used"], ascending=[True, True, False])
    out.to_csv(OUT, index=False)
    print(f"wrote {OUT.relative_to(ROOT)}: years {out['year'].min()}-{out['year'].max()}")


if __name__ == "__main__":
    args = sys.argv[1:]
    main(Path(args[args.index("--local") + 1]) if "--local" in args else None)
