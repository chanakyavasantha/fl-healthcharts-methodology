# FL Health CHARTS County Indicator Methodology

This repository documents a reproducible method for turning Florida Health CHARTS
County Health Status Summary profiles into a county-by-indicator workbook.

The project is intentionally framed as a methodology package rather than a
scraping project. It records:

- the public report endpoint used by FL Health CHARTS,
- the county and year parameters needed to reproduce the extract,
- the indicator crosswalk between local planning labels and official source
  labels,
- the parsing method for the public summary table, and
- a QA sheet that reconciles each extracted row against the Florida state rate.

## Source

Public report:

https://www.flhealthcharts.gov/ChartsDashboards/rdPage.aspx?rdReport=HealthStatusSummary.Report&rdRequestForwarding=Form

The report accepts county and year selections through query parameters:

```text
ddlCounty={county_code}
ddlYear={profile_year}
```

Example:

```text
https://www.flhealthcharts.gov/ChartsDashboards/rdPage.aspx?rdReport=HealthStatusSummary.Report&rdRequestForwarding=Form&ddlCounty=2&ddlYear=2021
```

## What It Produces

The workbook contains:

- `Filled Rates`: initiative, indicator, units, state rate, and selected county
  rates.
- `QA Source`: one row per county/indicator match, including source label,
  source year, source measure, county value, state value, and reconciliation
  status.
- `Indicator Crosswalk`: local indicator labels mapped to official FL Health
  CHARTS labels.
- `Average Check`: diagnostic comparison between the selected-county simple
  average and the Florida state-rate column.

## Quick Start

Use Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
python -m fl_healthcharts_methodology build --output outputs/initiative_indicator_county_rates.xlsx
```

The command fetches the public county summary pages for the configured counties,
parses the Health Status Summary table, and writes an Excel workbook.

## Methodology

1. Select the county profile year. The default is `2021`, which corresponds to
   many `2019-21` three-year rates in the report.
2. Fetch one County Health Status Summary profile per county.
3. Parse the `dtHealthStatusSummary` table.
4. Match each desired planning indicator to its official source indicator label.
5. Extract the `County` and `State` values from the matched row.
6. Reconcile the source `State` value against the expected Florida state rate.
7. Calculate a selected-county simple average for each row as a diagnostic.
8. Write the filled workbook and QA documentation.

The average check is intentionally diagnostic. The Florida state rate is a
statewide source value, not the unweighted average of the selected counties, so
differences can be valid and expected.

## Data Scope

The default county set is:

Baker, Bradford, Columbia, Dixie, Gilchrist, Hamilton, Lafayette, Levy, Nassau,
Putnam, Suwannee, and Union.

The default indicator set is defined in
[`src/fl_healthcharts_methodology/config.py`](src/fl_healthcharts_methodology/config.py).

## Notes

- Generated workbooks and downloaded HTML pages are intentionally ignored by git.
- The public site is owned by the Florida Department of Health. Cite FL Health
  CHARTS as the underlying data source when publishing derived outputs.
- If the source site changes labels or table markup, update the indicator
  crosswalk and parser tests together.
