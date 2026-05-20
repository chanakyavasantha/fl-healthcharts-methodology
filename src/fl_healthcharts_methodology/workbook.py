"""Build the county indicator workbook."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from .config import COUNTIES, INDICATORS, County, Indicator
from .fetch import fetch_to_directory
from .parser import SourceRow, parse_profile_table
from .validation import compare_simple_average


def style_sheet(ws, freeze_cell: Optional[str] = "F2") -> None:
    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(color="FFFFFF", bold=True)
    thin = Side(style="thin", color="D9E2F3")
    border = Border(top=thin, bottom=thin, left=thin, right=thin)
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = border
    if freeze_cell:
        ws.freeze_panes = freeze_cell
    ws.auto_filter.ref = ws.dimensions


def set_widths(ws, widths: list[int]) -> None:
    for index, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(index)].width = width


def build_workbook(
    county_rows: dict[str, dict[str, SourceRow]],
    output_path: Path,
    counties: tuple[County, ...] = COUNTIES,
    indicators: tuple[Indicator, ...] = INDICATORS,
) -> Path:
    wb = Workbook()
    filled = wb.active
    filled.title = "Filled Rates"
    filled.append(["Initiative", "Indicator", "Units", "Why It Matters", "Florida State Rate"] + [county.name for county in counties])

    qa = wb.create_sheet("QA Source")
    qa.append(["County", "Workbook Indicator", "Source Indicator", "Source Year(s)", "Source Measure", "County Value", "State Value", "State Check"])

    crosswalk = wb.create_sheet("Indicator Crosswalk")
    crosswalk.append(["Workbook Indicator", "FL Health CHARTS Source Indicator"])

    average_check = wb.create_sheet("Average Check")
    average_check.append([
        "Indicator",
        "Units",
        "County Count",
        "Selected County Simple Average",
        "Florida State Rate",
        "Difference",
        "Result",
        "Method Note",
    ])

    for indicator in indicators:
        output_row = [
            indicator.initiative,
            indicator.label,
            indicator.units,
            indicator.why_it_matters,
            indicator.florida_state_rate,
        ]
        crosswalk.append([indicator.label, indicator.source_label])
        county_values: list[str] = []
        for county in counties:
            source_row = county_rows[county.name].get(indicator.source_label)
            if source_row is None:
                output_row.append("NOT FOUND")
                qa.append([county.name, indicator.label, indicator.source_label, "", "", "NOT FOUND", "", "NOT FOUND"])
                continue
            output_row.append(source_row.county_rate)
            county_values.append(source_row.county_rate)
            state_check = "OK" if source_row.state_rate == indicator.florida_state_rate else f"Expected {indicator.florida_state_rate}"
            qa.append([
                county.name,
                indicator.label,
                indicator.source_label,
                source_row.year,
                source_row.measure,
                source_row.county_rate,
                source_row.state_rate,
                state_check,
            ])
        filled.append(output_row)
        check = compare_simple_average(county_values, indicator.florida_state_rate)
        average_check.append([
            indicator.label,
            indicator.units,
            len(county_values),
            check.county_average,
            check.florida_state_rate,
            check.difference,
            check.result,
            "Diagnostic only: Florida state rate is statewide source value, not the unweighted average of selected counties.",
        ])

    style_sheet(filled, "F2")
    set_widths(filled, [16, 44, 20, 36, 16] + [13] * len(counties))
    for row_index in range(2, filled.max_row + 1):
        filled.row_dimensions[row_index].height = 42

    style_sheet(qa, "A2")
    set_widths(qa, [14, 42, 72, 14, 24, 14, 14, 16])

    style_sheet(crosswalk, "A2")
    set_widths(crosswalk, [48, 86])

    style_sheet(average_check, "A2")
    set_widths(average_check, [48, 20, 14, 24, 18, 14, 12, 90])
    for row in average_check.iter_rows(min_row=2, min_col=4, max_col=6):
        for cell in row:
            cell.number_format = "0.0"

    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)
    return output_path


def build_from_public_profiles(output_path: Path, raw_dir: Path, year: Optional[int] = None) -> Path:
    files = fetch_to_directory(COUNTIES, raw_dir, year=year)
    county_rows = {
        county_name: parse_profile_table(path.read_text(encoding="utf-8", errors="replace"))
        for county_name, path in files.items()
    }
    return build_workbook(county_rows, output_path)
