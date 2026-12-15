"""Recompute numeric claims and import the supported subset of de-identified FHIR R4."""

from datetime import date
from decimal import ROUND_HALF_UP, Decimal, localcontext
from typing import Annotated, Literal

from pydantic import Field

from ..core import Contract, Data, Nonnegative, require
from ..lab_units import LAB_REFS, canonical
from ..registry import catalog, dispatch, register
from .laboratory import ALL, Label, LabValue, Normalized, normalize, observation_messages


class Gestation(Contract):
    weeks: Annotated[int, Field(ge=0, le=42)]
    days: Annotated[int, Field(ge=0, le=6)]


type ClaimValue = float | Annotated[str, Field(pattern=r"^\d{4}-\d{2}-\d{2}$")] | Gestation | None


class Claim(Contract):
    calculator: Label
    inputs: Data
    field: (
        Annotated[str, Field(pattern=r"^[a-zA-Z0-9_-]+(\.[a-zA-Z0-9_-]+){0,7}$", max_length=160)] | None
    ) = None
    reported_value: ClaimValue
    reported_unit: Label | None = None
    decimals: Annotated[int, Field(ge=0, le=12)] | None = None
    reported_comparator: Literal["=", "<", "<=", ">", ">=", "missing", "not_detected", "unsupported"] = (
        "="
    )


# Bind units to result fields, not numbers, user-provided claims or arbitrary suffixes.
_UNITS = {
    "bmi_kg_m2": "kg/m²",
    "ldl_mg_dl": "mg/dL",
    "vldl_mg_dl": "mg/dL",
    "non_hdl_mg_dl": "mg/dL",
    "mg_dl": "mg/dL",
    "mmol_l": "mmol/L",
    "martin_factor": "1",
    "ir": "1",
    "ratio": "1",
    "issue_count": "1",
    "nlr": "1",
    "egfr_ml_min_1_73m2": "mL/min/1.73m²",
    "creatinine_estimate": "mL/min/1.73m²",
    "cystatin_estimate": "mL/min/1.73m²",
    "mg_g": "mg/g",
    "mg_mmol": "mg/mmol",
    "saturation_percent": "%",
    "gmi_percent": "%",
    "relative_percent": "%",
    "rcv_percent": "%",
    "cv_percent": "%",
    "mcv_fl": "fL",
    "mch_pg": "pg",
    "mchc_g_dl": "g/dL",
    "globulin_g_l": "g/L",
    "albumin_globulin_ratio": "1",
    "tibc_ug_dl": "µg/dL",
    "gap_mmol_l": "mmol/L",
    "calculated_mosm_kg": "mOsm/kg",
    "gap_mosm_kg": "mOsm/kg",
    "elemental_mg": "mg",
    "compound_mg": "mg",
    "elemental_mmol": "mmol",
    "elemental_meq": "mEq",
    "reported_percent": "%",
    "known_mg_day": "mg/day",
    "mg_day": "mg/day",
    "mg_kg_day": "mg/kg/day",
    "percentage_points": "pp",
    "phenoage_years": "years",
}


def lookup(result: Data, path: str) -> tuple[int | float | None, str | None, str]:
    obj: object = result
    owner: Data = {}
    for key in path.split("."):
        if isinstance(obj, dict) and key in obj:
            owner = obj
            obj = obj[key]
        elif isinstance(obj, list) and key.isdecimal() and int(key) < len(obj):
            obj = obj[int(key)]
            owner = {}
        else:
            raise ValueError("Unknown result field")
    if isinstance(obj, bool) or (obj is not None and not isinstance(obj, (int, float))):
        raise ValueError("Choose a numeric or null result field")
    unit = owner.get("unit") if key in {"value", "change", "lower", "upper", "mad"} else _UNITS.get(key)
    if (
        key in {"per_day", "ols_per_day", "theil_sen_per_day", "per_month", "per_year"}
        and "unit" in owner
    ):
        unit = ("pp" if owner["unit"] == "%" else owner["unit"]) + "/" + key.rsplit("_", 1)[1]
    if key == "value" and owner.get("issue"):
        return obj, unit, "unsupported"
    return obj, unit, owner.get("comparator", "=") if key == "value" else "="


@register(
    "verify-answer",
    "structured-replay",
    "decimal-rounding ucum",
    "Rerun the original calculator with inputs and compare a numeric result path, date or gestational duration to a reported value. Exact by default. Optional decimal places use half-up rounding.",
    "Checks reporting against the same equation only. Review original inputs, source warnings and unit_checked. Optimization and recursive verification are excluded.",
    ages=ALL,
    kind="arithmetic",
    version="2.0.0",
    matches=bool,
    resolved_field=str,
    expected=float | str | None,
    display_value=float | str | None,
    reported_value=ClaimValue,
    absolute_difference=float | None,
    expected_unit=str | None,
    expected_comparator=str,
    unit_checked=bool,
    reason=str,
    original_method=str,
    original_version=str,
    original_warnings=list[str],
    original_notes=list[str],
    original_evidence=Data,
    original_quality=Data,
)
def verify(x: Claim, *, include_specialist: bool = False) -> Data:
    methods = catalog(include_specialist=include_specialist)
    require(
        x.calculator in methods
        and x.calculator != "verify-answer"
        and methods[x.calculator].category != "optimization",
        "Unsupported replay",
    )
    answer = dispatch(methods, x.calculator, x.inputs)
    path = (x.field or "").removeprefix("result.")
    # Only singleton conversions have a default. Never guess which result an
    # agent intended from a panel, a ratio breakdown or an estimate and score.
    defaults = {"lab-conversion": "observation.value", "fhir-observation": "normalized.value"}
    if x.calculator in defaults and path in {"", "value", "result"}:
        path = defaults[x.calculator]
    reported = x.reported_value
    expected: int | float | str | None
    calendar = x.calculator == "pregnancy-dates" and path in ("due_date", "estimated_conception")
    if calendar:
        require(
            isinstance(reported, str)
            and x.decimals is None
            and x.reported_unit is None
            and x.reported_comparator == "=",
            "Use an ISO date for this result",
        )
        date.fromisoformat(str(reported))
        expected, unit, comp = answer["result"][path], None, "="
    else:
        if isinstance(reported, Gestation):
            require(
                x.calculator == "pregnancy-dates" and path == "gestational_days" and x.decimals is None,
                "Use weeks and days only for gestational_days",
            )
            reported = reported.weeks * 7 + reported.days
        require(not isinstance(reported, str), "Use a number for this result")
        expected, unit, comp = lookup(answer["result"], path)
    unit = (methods[x.calculator].units or {}).get(path, unit)
    if x.calculator in {"apri", "fib-4"} and path == "score":
        unit = "1"
    display = expected
    if isinstance(expected, (int, float)) and x.decimals is not None:
        with localcontext() as ctx:
            ctx.prec = 330
            display = float(
                Decimal(str(expected)).quantize(Decimal(1).scaleb(-x.decimals), rounding=ROUND_HALF_UP)
            )
    diff = (
        float(abs(Decimal(str(expected)) - Decimal(str(reported))))
        if isinstance(expected, (int, float)) and reported is not None
        else None
    )
    checked = x.reported_unit is not None and unit is not None
    reason = "match"
    if x.reported_comparator != comp:
        reason = "comparator_mismatch"
    elif x.reported_unit is not None and unit is None:
        reason = "unverified_unit"
    elif x.reported_unit and unit and canonical(x.reported_unit) != canonical(unit):
        reason = "unit_mismatch"
    elif calendar and display != reported:
        reason = "date_mismatch"
    elif display != reported:
        reason = "missing_value_mismatch" if diff is None else "numeric_mismatch"
    warnings = list(answer["warnings"])
    if reason != "match":
        warnings.append(
            {
                "unverified_unit": "The reported unit could not be verified.",
                "unit_mismatch": "The reported unit differs from the calculated unit.",
                "comparator_mismatch": "The reported qualifier differs from the original result.",
                "date_mismatch": "The reported date differs from the calculated date.",
                "missing_value_mismatch": "The reported and calculated values differ in availability.",
                "numeric_mismatch": "The reported number differs from the recalculated result.",
            }[reason]
        )
    return dict(
        matches=reason == "match",
        resolved_field=path,
        expected=expected,
        display_value=display,
        reported_value=x.reported_value,
        expected_unit=unit,
        unit_checked=checked,
        reason=reason,
        expected_comparator=comp,
        absolute_difference=diff,
        original_method=answer["method"],
        original_version=answer["method_version"],
        original_warnings=answer["warnings"],
        original_notes=answer["notes"],
        _warnings=warnings,
        _notes=answer["notes"],
        _estimated=answer["quality"]["estimated_inputs"],
        original_evidence=answer["evidence"],
        original_quality=answer["quality"],
        _missing=answer["quality"]["missing_inputs"],
    )


class Coding(Contract):
    system: Literal["http://loinc.org"]
    code: Annotated[str, Field(pattern=r"^[0-9]{1,8}-[0-9]$")]
    display: Annotated[str, Field(max_length=256)] | None = None


class TestCode(Contract):
    coding: Annotated[list[Coding], Field(min_length=1, max_length=1)]


class Quantity(Contract):
    system: Literal["http://unitsofmeasure.org"]
    code: Label
    unit: Label | None = None
    value: Nonnegative
    comparator: Literal["<", "<=", ">", ">="] | None = None


class Interval(Contract):
    low: Quantity | None = None
    high: Quantity | None = None


class Observation(Contract):
    resourceType: Literal["Observation"]
    status: Literal["final", "amended", "corrected"]
    code: TestCode
    valueQuantity: Quantity
    effectiveDateTime: Label | None = None
    referenceRange: Annotated[list[Interval], Field(max_length=1)] = Field(default_factory=list)


class Binding(Contract):
    code: Annotated[str, Field(pattern=r"^[0-9]{1,8}-[0-9]$")]
    analyte: Label
    specimen: Literal["serum", "plasma", "blood", "urine"]
    ucum: Label


class Import(Contract):
    observation: Observation
    binding: Binding
    target: Label = "si"


@register(
    "fhir-observation",
    "r4-lab-import",
    "fhir-r4 loinc-license " + LAB_REFS,
    "Normalize one de-identified, final FHIR R4 Observation with a LOINC identifier, UCUM quantity and optional single reference interval.",
    "Use a verified local binding for the LOINC identifier, analyte, specimen and source UCUM code. No terminology lookup. Original coding describes only the original quantity.",
    ages=ALL,
    kind="arithmetic",
    normalized=Normalized,
    original_code=Coding,
    convertible=bool,
)
def fhir(x: Import) -> Data:
    obs = x.observation
    code = obs.code.coding[0]
    q = obs.valueQuantity
    match = x.binding
    require(
        code.code == match.code and q.code == match.ucum and q.code.isascii(),
        "Unexpected code or source unit",
    )
    interval = obs.referenceRange[0] if obs.referenceRange else Interval()
    for v in (q, interval.low, interval.high):
        if v:
            require(
                v.code == q.code and (v.unit is None or canonical(v.unit) == canonical(v.code)),
                "Conflicting units",
            )
            require(v is q or v.comparator is None, "Unsupported bound comparator")
    row = LabValue(
        analyte=match.analyte,
        unit=q.code,
        value=q.value,
        specimen=match.specimen,
        collected_at=obs.effectiveDateTime,
        comparator=q.comparator or "=",
        lower=interval.low.value if interval.low else None,
        upper=interval.high.value if interval.high else None,
    )
    normalized = normalize(row, x.target)
    return dict(
        **observation_messages([normalized]),
        normalized=normalized,
        original_code=code,
        convertible=normalized.issue is None,
        _missing=[match.analyte] if normalized.issue else [],
    )
