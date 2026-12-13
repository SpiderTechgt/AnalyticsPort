"""Append this month's DB-Engines top 20 to data/dbengines_monthly.csv.

DB-Engines publishes a new ranking at the start of each month. This takes one
snapshot per month; re-running in the same month does nothing.

Run from the repo root:  python src/fetch_dbengines.py
"""
import datetime as dt
import io
import re
import ssl
import tempfile
from pathlib import Path
from urllib.parse import urlparse

import certifi
import pandas as pd
import requests
from cryptography import x509
from cryptography.hazmat.primitives.serialization import Encoding, pkcs7
from cryptography.x509.oid import AuthorityInformationAccessOID

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "dbengines_monthly.csv"
URL = "https://db-engines.com/en/ranking"
HEADERS = {"User-Agent": "AnalyticsPort/1.0 (+https://github.com/SpiderTechgt/AnalyticsPort)"}
TOP_N = 20


def clean_name(value: str) -> str:
    # Drop trailing notes the page appends to some names.
    value = re.split(r"\s{2,}|Detailed vendor-provided information", str(value))[0]
    return value.strip()


def bundle_with_issuer(host: str) -> str:
    """Build a CA bundle that adds the site's missing intermediate certificate.

    Some servers send only their own certificate and rely on browsers to fetch
    the intermediate from the "CA Issuers" URL inside it. Python doesn't do that,
    so we do it here. The intermediate is still checked against the standard
    trusted roots, so verification stays fully on.
    """
    leaf = x509.load_pem_x509_certificate(ssl.get_server_certificate((host, 443)).encode())
    aia = leaf.extensions.get_extension_for_class(x509.AuthorityInformationAccess).value
    issuer_url = next(d.access_location.value for d in aia
                      if d.access_method == AuthorityInformationAccessOID.CA_ISSUERS)
    raw = requests.get(issuer_url, headers=HEADERS, timeout=30).content
    try:
        issuers = [x509.load_der_x509_certificate(raw)]
    except ValueError:
        try:
            issuers = [x509.load_pem_x509_certificate(raw)]
        except ValueError:
            issuers = pkcs7.load_der_pkcs7_certificates(raw)
    pem = Path(certifi.where()).read_text() + "".join(
        c.public_bytes(Encoding.PEM).decode() for c in issuers)
    bundle = tempfile.NamedTemporaryFile("w", suffix=".pem", delete=False)
    bundle.write(pem)
    bundle.close()
    print(f"added intermediate certificate from {issuer_url}")
    return bundle.name


def get(url: str) -> requests.Response:
    try:
        return requests.get(url, headers=HEADERS, timeout=60)
    except requests.exceptions.SSLError:
        return requests.get(url, headers=HEADERS, timeout=60,
                            verify=bundle_with_issuer(urlparse(url).hostname))


def parse(html: str) -> pd.DataFrame:
    tables = pd.read_html(io.StringIO(html), match="Oracle")
    table = max(tables, key=len)
    table.columns = [" ".join(map(str, c)) if isinstance(c, tuple) else str(c) for c in table.columns]

    # The name column is the one where some cell starts with "Oracle".
    name_col = next(c for c in table.columns
                    if table[c].astype(str).str.match(r"^Oracle\b").any())
    # The current score is the first column of decimal numbers (ranks are integers,
    # and the change columns can be negative).
    score_col = None
    for c in table.columns:
        nums = pd.to_numeric(table[c], errors="coerce")
        if nums.notna().mean() > 0.8 and (nums % 1 != 0).mean() > 0.5 and (nums > 0).all():
            score_col = c
            break
    if score_col is None:
        raise ValueError("could not find the score column")

    df = pd.DataFrame({
        "system": table[name_col].map(clean_name),
        "score": pd.to_numeric(table[score_col], errors="coerce"),
    }).dropna().drop_duplicates("system")
    df = df.sort_values("score", ascending=False).head(TOP_N).reset_index(drop=True)
    df.insert(0, "rank", df.index + 1)
    return df


def validate(df: pd.DataFrame):
    if len(df) < TOP_N:
        raise ValueError(f"only {len(df)} rows parsed")
    if not df["system"].str.fullmatch("Oracle").any():
        raise ValueError("Oracle missing from parsed ranking")
    if not 300 < df["score"].iloc[0] < 3000:
        raise ValueError(f"top score {df['score'].iloc[0]} looks wrong")


def main():
    month = dt.date.today().strftime("%Y-%m")
    existing = pd.read_csv(OUT) if OUT.exists() else pd.DataFrame(columns=["month", "rank", "system", "score"])
    if month in set(existing["month"].astype(str)):
        print(f"{month}: snapshot already stored, nothing to do")
        return
    resp = get(URL)
    resp.raise_for_status()
    df = parse(resp.text)
    validate(df)
    df.insert(0, "month", month)
    pd.concat([existing, df], ignore_index=True).to_csv(OUT, index=False)
    print(f"{month}: stored top {len(df)} (leader {df['system'].iloc[0]} {df['score'].iloc[0]:.2f})")


if __name__ == "__main__":
    main()
