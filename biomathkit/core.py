"""Numerical contracts. This module has no server or network dependencies."""

import calendar
import hashlib
import json
import os
from datetime import date
from functools import cache
from pathlib import Path
from typing import Annotated, Any, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .fields import describe

type Data = dict[str, Any]
Sex = Literal["female", "male"]
Positive = Annotated[float, Field(gt=0, le=1e7)]
Nonnegative = Annotated[float, Field(ge=0, le=1e7)]
Weight = Annotated[float, Field(gt=0, le=700)]
Height = Annotated[float, Field(gt=0, le=300)]
Percent = Annotated[float, Field(ge=0, le=100)]
Adult = Annotated[float, Field(ge=18, lt=125)]


class Contract(BaseModel):
    model_config = ConfigDict(
        json_schema_extra=describe,
        extra="forbid",
        strict=True,
        allow_inf_nan=False,
        hide_input_in_errors=True,
        frozen=True,
    )


class Age(Contract):
    """Supply one age or two ISO calendar dates. Dates never leave the calculation."""

    age_days: Annotated[int, Field(ge=0, lt=45657)] | None = None
    age_months: Annotated[float, Field(ge=0, lt=1500)] | None = None
    age_years: Annotated[float, Field(ge=0, lt=125)] | None = None
    birth_date: Annotated[str, Field(pattern=r"^\d{4}-\d{2}-\d{2}$")] | None = None
    measurement_date: Annotated[str, Field(pattern=r"^\d{4}-\d{2}-\d{2}$")] | None = None

    @model_validator(mode="after")
    def check_age(self) -> Self:
        if (self.birth_date is None) != (self.measurement_date is None) or sum(
            i is not None for i in [self.age_days, self.age_months, self.age_years, self.birth_date]
        ) != 1:
            raise ValueError("Provide one age or a date pair")
        if not 0 <= self.months < 1500:
            raise ValueError("Outside supported age range")
        return self

    @property
    def months(self) -> float:
        if self.age_months is not None:
            return self.age_months
        if self.age_years is not None:
            return self.age_years * 12
        if self.age_days is not None:
            return self.age_days / 30.4375
        a = date.fromisoformat(str(self.birth_date))
        b = date.fromisoformat(str(self.measurement_date))
        m = (b.year - a.year) * 12 + b.month - a.month

        def anniversary(index: int) -> date:
            year, month = divmod(a.year * 12 + a.month - 1 + index, 12)
            return date(year, month + 1, min(a.day, calendar.monthrange(year, month + 1)[1]))

        if b < anniversary(m):
            m -= 1
        start = anniversary(m)
        return m + (b - start).days / (anniversary(m + 1) - start).days

    @property
    def days(self) -> int:
        if self.birth_date:
            return (
                date.fromisoformat(str(self.measurement_date)) - date.fromisoformat(self.birth_date)
            ).days
        return round(self.months * 30.4375)


ROOT = Path(__file__).parent / "datasets"
MANIFEST: Data = json.loads((ROOT / "manifest.json").read_text())


class DatasetUnavailable(RuntimeError):
    """This reference requires an operator-provided data file."""


def dataset_path(name: str) -> Path | None:
    if name == "cdc.json":
        return ROOT / name
    directory = os.getenv("BIOMATHKIT_DATA_DIR")
    if directory:
        path = Path(directory) / name
        if path.is_file():
            return path
    return None


@cache
def table(name: str) -> Data:
    filename = name + ".json"
    expected = MANIFEST[filename]["sha256"]
    path = dataset_path(filename)
    if path is None:
        raise DatasetUnavailable(f"{filename} requires a verified file in BIOMATHKIT_DATA_DIR")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise RuntimeError(f"Dataset integrity check failed for {name}")
    result: Data = json.loads(raw)
    return result


def verify_data() -> None:
    table.cache_clear()
    for name in MANIFEST:
        if dataset_path(name) is not None:
            table(name.removesuffix(".json"))


def require(test: bool, reason: str) -> None:
    if not test:
        raise ValueError(reason)
