"""Parse the public FL Health CHARTS Health Status Summary table."""

from __future__ import annotations

import html
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class SourceRow:
    title: str
    year: str
    measure: str
    county_rate: str
    state_rate: str


def strip_tags(value: str) -> str:
    value = re.sub(r"<script\b.*?</script>", "", value, flags=re.I | re.S)
    value = re.sub(r"<style\b.*?</style>", "", value, flags=re.I | re.S)
    value = re.sub(r"<[^>]+>", "", value)
    value = html.unescape(value)
    return re.sub(r"\s+", " ", value).strip()


def extract_td(row_html: str, cell_id_prefix: str) -> str:
    match = re.search(
        rf"<TD\b[^>]*id=\"{re.escape(cell_id_prefix)}_[^\"]*\"[^>]*>(.*?)</TD>",
        row_html,
        flags=re.I | re.S,
    )
    return strip_tags(match.group(1)) if match else ""


def extract_title(row_html: str) -> str:
    match = re.search(
        r"<TD\b[^>]*id=\"colTitle_[^\"]*\"[^>]*>(.*?)</TD>",
        row_html,
        flags=re.I | re.S,
    )
    if not match:
        return ""
    title_cell = match.group(1)
    title_match = re.search(r"<SPAN\b[^>]*id=\"lblTitle_[^\"]*\"[^>]*>(.*?)</SPAN>", title_cell, flags=re.I | re.S)
    return strip_tags(title_match.group(1)) if title_match else strip_tags(title_cell)


def parse_profile_table(html_text: str) -> dict[str, SourceRow]:
    rows: dict[str, SourceRow] = {}
    for row_match in re.finditer(r"<TR\b[^>]*\bRow=\"\d+\"[^>]*>.*?</TR>", html_text, flags=re.I | re.S):
        row_html = row_match.group(0)
        title = extract_title(row_html)
        year = extract_td(row_html, "colDataYear")
        measure = extract_td(row_html, "colRateType")
        county_rate = extract_td(row_html, "colCountyRate")
        state_rate = extract_td(row_html, "colStateRate")
        if title and year and (county_rate or state_rate):
            rows[title] = SourceRow(title, year, measure, county_rate, state_rate)
    return rows

