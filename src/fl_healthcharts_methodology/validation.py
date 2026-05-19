"""Validation helpers for workbook methodology checks."""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class AverageCheck:
    county_average: float | None
    florida_state_rate: float | None
    difference: float | None
    result: str


def parse_number(value: str) -> float | None:
    cleaned = re.sub(r"[$,%\s]", "", value)
    cleaned = cleaned.replace(",", "")
    if not cleaned:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def compare_simple_average(county_values: list[str], florida_state_rate: str, tolerance: float = 0.05) -> AverageCheck:
    numbers = [parse_number(value) for value in county_values]
    numbers = [value for value in numbers if value is not None]
    state = parse_number(florida_state_rate)
    if not numbers or state is None:
        return AverageCheck(None, state, None, "NOT TESTED")
    average = sum(numbers) / len(numbers)
    difference = average - state
    result = "MATCH" if abs(difference) <= tolerance else "DIFF"
    return AverageCheck(average, state, difference, result)

