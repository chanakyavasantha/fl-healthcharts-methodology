"""Configuration for the default county indicator workbook."""

from __future__ import annotations

from dataclasses import dataclass
import os


FALLBACK_PROFILE_YEAR = 2024
PROFILE_YEAR_ENV_VAR = "FL_HEALTHCHARTS_PROFILE_YEAR"


def get_default_profile_year() -> int:
    raw_year = os.environ.get(PROFILE_YEAR_ENV_VAR)
    if raw_year is None:
        return FALLBACK_PROFILE_YEAR
    try:
        return int(raw_year)
    except ValueError as exc:
        raise ValueError(f"{PROFILE_YEAR_ENV_VAR} must be an integer year.") from exc


@dataclass(frozen=True)
class County:
    name: str
    code: int


@dataclass(frozen=True)
class Indicator:
    initiative: str
    label: str
    units: str
    why_it_matters: str
    florida_state_rate: str
    source_label: str


COUNTIES: tuple[County, ...] = (
    County("Baker", 2),
    County("Bradford", 4),
    County("Columbia", 12),
    County("Dixie", 15),
    County("Gilchrist", 21),
    County("Hamilton", 24),
    County("Lafayette", 34),
    County("Levy", 38),
    County("Nassau", 45),
    County("Putnam", 54),
    County("Suwannee", 61),
    County("Union", 63),
)


INDICATORS: tuple[Indicator, ...] = (
    Indicator("Init 4 BH", "Adults With Depressive Disorder (lifetime diagnosis)", "Percent", "Initiative 4 patient panel sizing for CoCM", "17.7%", "Adults Who Have Ever Been Told They Had a Depressive Disorder"),
    Indicator("Init 4 BH", "Deaths From Suicide", "Per 100,000 (3-yr)", "Initiative 4 crisis response volume", "13.8", "Deaths From Suicide"),
    Indicator("Init 4 BH", "Adults with Mental Health Days >=14 per month", "Percent", "Initiative 4 burden proxy", "13.8%", "Adults Who Had Poor Mental Health on 14 or More of the Past 30 Days"),
    Indicator("Init 5 Endo", "Hospitalizations From Diabetes (any listed)", "Per 100,000 (3-yr)", "Initiative 5 endocrinology demand", "2,243.4", "Hospitalizations From or With Diabetes as Any Listed Diagnosis"),
    Indicator("Init 5 Endo", "Deaths From Diabetes", "Per 100,000 (3-yr)", "Initiative 5 outcome denominator", "22.4", "Deaths From Diabetes"),
    Indicator("Init 5 Endo", "Diabetes-Attributable Lower Extremity Amputations", "Per 100,000 (3-yr)", "Severe outcome marker", "37.2", "Hospitalizations From or With Diabetes as Any Listed Diagnosis Which Resulted in a Diabetes-Attributable Amputation of a Lower Extremity"),
    Indicator("Init 5 Pulm", "Hospitalizations From CLRD (asthma incl.)", "Per 100,000 (3-yr)", "Initiative 5 pulmonology demand", "183.7", "Hospitalizations From Chronic Lower Respiratory Disease (CLRD) (Including Asthma)"),
    Indicator("Init 5 Pulm", "Hospitalizations From or With Asthma", "Per 100,000 (3-yr)", "Asthma volume", "630.1", "Hospitalizations From or With Asthma as Any Listed Diagnosis"),
    Indicator("Init 5 Pulm", "Deaths From CLRD", "Per 100,000 (3-yr)", "CLRD outcome", "33.6", "Deaths From Chronic Lower Respiratory Disease (CLRD)"),
    Indicator("Init 7 Stroke", "Hospitalizations From Stroke", "Per 100,000 (3-yr)", "Initiative 7 telestroke demand", "228.4", "Hospitalizations From Stroke"),
    Indicator("Init 7 Stroke", "Deaths From Stroke", "Per 100,000 (3-yr)", "Initiative 7 outcome", "43.2", "Deaths From Stroke"),
    Indicator("Init 5 Cancer", "Lung Cancer Incidence", "Per 100,000 (3-yr)", "Initiative 5 oncology demand", "55.8", "Lung Cancer Incidence"),
    Indicator("Init 14 Diag", "Female Breast Cancer Incidence", "Per 100,000 females", "Initiative 14 AI module utilization", "123.3", "Female Breast Cancer Incidence"),
    Indicator("Init 14 Diag", "Colorectal Cancer Incidence", "Per 100,000", "Initiative 14 screening pathway", "35.5", "Colorectal Cancer Incidence"),
    Indicator("Init 5 Cardio", "Hospitalizations With Congestive Heart Failure", "Per 100,000 (3-yr)", "Initiative 5 cardio demand (if added)", "1,243.4", "Hospitalizations From or With Congestive Heart Failure as Any Listed Diagnosis"),
    Indicator("Init 7 / Init 5", "Hospitalizations From Coronary Heart Disease", "Per 100,000 (3-yr)", "Vascular service line demand", "250.7", "Hospitalizations From Coronary Heart Disease"),
    Indicator("Cross-cutting", "Population With Health Insurance (non-institutional)", "Percent", "Section H payer mix anchor", "87.4%", "Population Non-Institutionalized Civilians With Health Insurance"),
    Indicator("Cross-cutting", "Individuals Below Poverty Level", "Percent", "Medicaid eligibility proxy", "13.1%", "Individuals Below Poverty Level"),
    Indicator("Cross-cutting", "Licensed FL Family Practice Physicians", "Per 100,000", "Spoke clinical capacity baseline", "18.8", "Licensed Florida Family Practice Physicians"),
    Indicator("Cross-cutting", "Hospital Beds", "Per 100,000", "Acute care capacity", "311.6", "Hospital Beds"),
)
