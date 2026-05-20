"""Validation helpers for workbook methodology checks."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class AverageCheck:
    county_average: Optional[float]
    florida_state_rate: Optional[float]
    difference: Optional[float]
    result: str


def parse_number(value: str) -> Optional[float]:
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
