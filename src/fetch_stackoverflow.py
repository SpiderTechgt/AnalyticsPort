"""Download Stack Overflow Developer Survey raw data and compute platform usage.

For each survey year, this computes the share of respondents who said they
worked with each database and cloud platform in the past year. The denominator
is everyone who answered that question, which is how Stack Overflow reports it.

Output: data/so_survey_usage.csv  (year, category, technology, pct_used, respondents)

Years already in the output are skipped unless --force is passed. Years whose
dataset isn't published yet (HTTP 404) are skipped, so the next scheduled run
picks them up automatically once Stack Overflow releases them.

Run from the repo root:  python src/fetch_stackoverflow.py [--force]
"""
import io
import sys
import zipfile
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "so_survey_usage.csv"
RAW = ROOT / "raw"
YEARS = [2023, 2024, 2025, 2026]
URL = "https://survey.stackoverflow.co/datasets/stack-overflow-developer-survey-{year}.zip"
HEADERS = {"User-Agent": "AnalyticsPort/1.0 (+https://github.com/SpiderTechgt/AnalyticsPort)"}

# Survey column holding "worked with in the past year" answers, per category.
QUESTION_COLUMNS = {
    "database": ["DatabaseHaveWorkedWith"],
    "cloud": ["PlatformHaveWorkedWith"],
}

# The platform question also lists dev tools in some years (Docker, npm...).
# Keep only cloud providers so years stay comparable. Keys are lowercase
# substrings of the survey's labels; values are the display names we use.
CLOUD_PROVIDERS = {
    "amazon web services": "AWS",
    "aws": "AWS",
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
    "ovh": "OVH",
    "linode": "Akamai (Linode)",
    "render": "Render",
    "fly.io": "Fly.io",
    "scaleway": "Scaleway",
    "yandex cloud": "Yandex Cloud",
}


def cloud_name(label: str):
    low = label.lower()
    if "firebase" in low and "database" in low:  # a database, not the platform
        return None
    for key, name in CLOUD_PROVIDERS.items():
        if key in low:
            return name
    return None


def download(year: int):
    """Return the survey zip's bytes, or None if that year isn't published."""
    RAW.mkdir(exist_ok=True)
    cached = RAW / f"so_{year}.zip"
    if cached.exists():
        return cached.read_bytes()
    resp = requests.get(URL.format(year=year), headers=HEADERS, timeout=300)
    if resp.status_code == 404:
        return None
    resp.raise_for_status()
    if not resp.content.startswith(b"PK"):  # not a zip: likely a "coming soon" page
        return None
    cached.write_bytes(resp.content)
    return resp.content


def read_answers(zip_bytes: bytes) -> pd.DataFrame:
    wanted = {c for cols in QUESTION_COLUMNS.values() for c in cols}
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        name = next(n for n in zf.namelist() if n.endswith("survey_results_public.csv"))
        with zf.open(name) as fh:
            return pd.read_csv(fh, usecols=lambda c: c in wanted, dtype=str, low_memory=False)


def usage(answers: pd.Series, category: str) -> pd.DataFrame:
    answered = answers.dropna()
    pairs = answered.str.split(";").explode().str.strip().rename("name").reset_index()
    if category == "cloud":
        pairs["name"] = pairs["name"].map(cloud_name)
    # One respondent can reach the same provider through two labels; count them once.
    pairs = pairs.dropna().drop_duplicates()
    counts = pairs["name"].value_counts()
    return pd.DataFrame({
        "category": category,
        "technology": counts.index,
        "pct_used": (counts.values / len(answered) * 100).round(1),
        "respondents": len(answered),
    })


def main(force: bool = False):
    existing = pd.read_csv(OUT) if OUT.exists() else pd.DataFrame(
        columns=["year", "category", "technology", "pct_used", "respondents"])
    have = set(existing["year"].astype(int)) if len(existing) else set()
    frames = [existing]
    for year in YEARS:
        if year in have and not force:
            print(f"{year}: already in {OUT.name}, skipping")
            continue
        blob = download(year)
        if blob is None:
            print(f"{year}: dataset not published yet, skipping")
            continue
        df = read_answers(blob)
        for category, cols in QUESTION_COLUMNS.items():
            col = next((c for c in cols if c in df.columns), None)
            if col is None:
                print(f"{year}: no {category} column found, skipping that category")
                continue
            part = usage(df[col], category)
            part.insert(0, "year", year)
            frames.append(part)
        if force:
            frames[0] = frames[0][frames[0]["year"] != year]
        print(f"{year}: processed {len(df):,} responses")
    out = pd.concat(frames, ignore_index=True)
    out["year"] = out["year"].astype(int)
    out = out.sort_values(["year", "category", "pct_used"], ascending=[True, True, False])
    out.to_csv(OUT, index=False)
    print(f"wrote {OUT.relative_to(ROOT)} ({out['year'].nunique()} years)")


if __name__ == "__main__":
    main(force="--force" in sys.argv)
