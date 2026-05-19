"""Fetch public FL Health CHARTS county profile pages."""

from __future__ import annotations

from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .config import County


BASE_URL = "https://www.flhealthcharts.gov/ChartsDashboards/rdPage.aspx"


def build_report_url(county_code: int, year: int = 2021) -> str:
    query = urlencode(
        {
            "rdReport": "HealthStatusSummary.Report",
            "rdRequestForwarding": "Form",
            "ddlCounty": county_code,
            "ddlYear": year,
        }
    )
    return f"{BASE_URL}?{query}"


def fetch_county_profile(county: County, year: int = 2021, timeout: int = 30) -> str:
    request = Request(
        build_report_url(county.code, year),
        headers={"User-Agent": "fl-healthcharts-methodology/0.1"},
    )
    with urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8", errors="replace")


def fetch_to_directory(counties: tuple[County, ...], directory: Path, year: int = 2021) -> dict[str, Path]:
    directory.mkdir(parents=True, exist_ok=True)
    outputs: dict[str, Path] = {}
    for county in counties:
        html_text = fetch_county_profile(county, year=year)
        path = directory / f"county_{county.code:02d}_{county.name.lower().replace(' ', '_')}.html"
        path.write_text(html_text, encoding="utf-8")
        outputs[county.name] = path
    return outputs

