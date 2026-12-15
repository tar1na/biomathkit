"""Public HTTP response types and errors shared by OpenAPI and the manual."""

from typing import Any

from .core import Contract, Data
from .lab_units import LabRule
from .registry import Evidence, Quality


class Root(Contract):
    name: str
    docs: str
    source: str


class Health(Contract):
    status: str


class Readiness(Contract):
    ready: bool


class Build(Contract):
    version: str
    revision: str
    registry_version: str


class Source(Contract):
    license: str
    source: str


class Record(Contract):
    aliases: list[str]
    specialist: bool
    reference_files: list[str]
    result_units: dict[str, str]
    primary_reference: str
    evidence_type: str
    id: str
    method: str
    category: str
    population: str
    populations: list[str]
    min_years: float
    max_years_exclusive: float
    method_version: str
    formula: str
    limitations: str
    references: list[str]


class RecordDetail(Record):
    inputs: Data
    outputs: Data


class Dataset(Contract):
    edition: str
    calculators: list[str]
    bundled: bool
    available: bool
    sha256: str
    sources: list[str]


class Units(Contract):
    mass: list[str]
    length: list[str]
    age: list[str]
    energy: list[str]
    pressure: list[str]
    interval: list[str]
    mg_dl_to_mmol_l: dict[str, float]
    laboratory: dict[str, LabRule]


class ActivityBand(Contract):
    category: str
    lower_inclusive: float
    upper: float
    upper_inclusive: bool


class AgeGroup(Contract):
    min_age_years: int
    max_age_years_exclusive: int
    bands: list[ActivityBand]


class AdultLevels(Contract):
    calculator: str
    reference: str
    min_age_years: int
    bands: list[ActivityBand]


class DriLevels(Contract):
    calculator: str
    reference: str
    age_groups: list[AgeGroup]


class ActivityLevels(Contract):
    fao: AdultLevels
    dri: DriLevels


class Failure(Contract):
    code: str
    request_id: str | None = None


class ApiError(Contract):
    error: Failure


class BatchSuccess(Contract):
    calculator: str
    method: str
    method_version: str
    evidence: Evidence
    quality: Quality
    warnings: list[str]
    notes: list[str]
    result: Data


ERRORS = {
    400: "Malformed request or untrusted Host header.",
    401: "Missing or invalid bearer key for this operation.",
    403: "Origin is not allowed.",
    404: "Unknown resource or disabled feature.",
    405: "Unsupported HTTP method.",
    413: "Body exceeds the configured byte limit.",
    415: "Use application/json for POST requests.",
    422: "Malformed JSON, unsupported inputs or invalid batch size.",
    429: "Rate limit reached. Wait for Retry-After seconds.",
    500: "Unexpected failure. Report the request ID without the input.",
    503: "Concurrent request capacity exhausted or dependency unavailable. Missing reference files return dataset_unavailable.",
    504: "Request exceeded the configured time limit.",
}


def errors(*codes: int) -> dict[int | str, dict[str, Any]]:
    result: dict[int | str, dict[str, Any]] = {}
    for code in codes:
        entry: Data = {"description": ERRORS[code], "model": ApiError}
        if code == 401:
            entry["headers"] = {
                "WWW-Authenticate": {"schema": {"type": "string"}, "description": "Bearer challenge"}
            }
        if code == 429:
            entry["headers"] = {
                "Retry-After": {"schema": {"type": "integer"}, "description": "Delay in seconds"}
            }
        if code == 400:
            entry["content"] = {"text/plain": {"schema": {"type": "string"}}}
        result[code] = entry
    return result
