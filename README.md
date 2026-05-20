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

To select a different profile year for a single run, pass `--year`:

```bash
python -m fl_healthcharts_methodology build --year 2021 --output outputs/initiative_indicator_county_rates.xlsx
```

To change the default profile year for the shell session, set:

```bash
export FL_HEALTHCHARTS_PROFILE_YEAR=2021
```

## Methodology

1. Select the county profile year. The default is `2024`, unless
   `FL_HEALTHCHARTS_PROFILE_YEAR` is set. Pass `--year` to override it for a
   single run.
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

## Technical Processing Details

This project uses the public FL Health CHARTS report endpoint in the same way a
browser does after a user selects a county and year from the report form. It does
not use private credentials, hidden APIs, or browser automation.

### 1. Request Construction

The request URL is assembled in
[`src/fl_healthcharts_methodology/fetch.py`](src/fl_healthcharts_methodology/fetch.py):

```text
https://www.flhealthcharts.gov/ChartsDashboards/rdPage.aspx
  ?rdReport=HealthStatusSummary.Report
  &rdRequestForwarding=Form
  &ddlCounty={county_code}
  &ddlYear={profile_year}
```

For example, Baker County in the 2021 profile year is:

```text
ddlCounty=2
ddlYear=2021
```

The configured county codes are stored in
[`src/fl_healthcharts_methodology/config.py`](src/fl_healthcharts_methodology/config.py).

### 2. Public Page Fetch

`fetch_county_profile()` sends a normal HTTP request with a lightweight
methodology user agent:

```python
Request(url, headers={"User-Agent": "fl-healthcharts-methodology/0.1"})
```

`fetch_to_directory()` writes one raw HTML file per county under `data/raw/`.
Those raw files are generated artifacts and are ignored by git.

### 3. Table Parsing

The public page contains a report table with this identifier:

```text
dtHealthStatusSummary
```

The parser in
[`src/fl_healthcharts_methodology/parser.py`](src/fl_healthcharts_methodology/parser.py)
uses stable table cell IDs emitted by the FL Health CHARTS report engine:

```text
colTitle_Row{n}
colDataYear_Row{n}
colRateType_Row{n}
colCountyRate_Row{n}
colStateRate_Row{n}
```

For each report row, it extracts:

- official source indicator title,
- source year or year range,
- measure type,
- county value, and
- Florida state value.

HTML tags are stripped, entities are decoded, and repeated whitespace is
collapsed before matching.

### 4. Indicator Crosswalk

The workbook uses planning labels such as:

```text
Adults With Depressive Disorder (lifetime diagnosis)
```

FL Health CHARTS uses official source labels such as:

```text
Adults Who Have Ever Been Told They Had a Depressive Disorder
```

The crosswalk between these labels is declared in `INDICATORS` inside
`config.py`. Matching is exact against the official source label so the workflow
is auditable and avoids row-order assumptions.

### 5. Workbook Generation

The workbook builder in
[`src/fl_healthcharts_methodology/workbook.py`](src/fl_healthcharts_methodology/workbook.py)
creates four sheets:

| Sheet | Purpose |
| --- | --- |
| `Filled Rates` | Final planning table with county values filled in |
| `QA Source` | One source audit row per county and indicator |
| `Indicator Crosswalk` | Planning label to official FL Health CHARTS label |
| `Average Check` | Diagnostic comparison of selected-county average vs. Florida state rate |

The workbook is written with `openpyxl`. Generated `.xlsx` files are ignored by
git and can be recreated with:

```bash
python -m fl_healthcharts_methodology build --output outputs/initiative_indicator_county_rates.xlsx
```

### 6. Validation Checks

The workflow performs two validation styles:

1. **State-rate reconciliation:** each source row's Florida state value is
   compared with the configured `Florida State Rate`.
2. **Selected-county average diagnostic:** county values are parsed as numbers,
   averaged across the configured counties, and compared with the Florida state
   rate.

The second check is deliberately diagnostic. A statewide Florida rate is not the
same thing as an unweighted average of a selected subset of counties, so `DIFF`
results are expected for many or all rows.

Unit tests cover the HTML row parser and average-comparison logic:

```bash
PYTHONPATH=src python -m unittest discover -s tests
```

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
