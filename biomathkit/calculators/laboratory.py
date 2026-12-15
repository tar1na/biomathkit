"""Normalize structured observations without guessing identity or units."""

from datetime import datetime
from math import isclose
from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from ..core import Contract, Data, Nonnegative, require
from ..lab_units import LAB_REFS, LABS, scale
from ..registry import REGISTRY, register

ALL = (0, 125)
MATH = "arithmetic"
Label = Annotated[str, Field(min_length=1, max_length=64)]
Target = Literal[
    "si", "conventional", "lipid-panel", "homa1", "quicki", "phenoage", "estimated-average-glucose"
]
Comparator = Literal["=", "<", "<=", ">", ">=", "missing", "not_detected"]


class LabValue(Contract):
    analyte: Label = Field(
        description="Canonical lab ID, case-insensitive. Supported values include "
        + ", ".join(sorted(LABS))
        + "."
    )
    unit: Label | None = None
    value: Nonnegative | None = None
    comparator: Comparator = "="
    specimen: Literal["serum", "plasma", "blood", "urine"] | None = None
    collected_at: Label | None = None
    sample_id: Label | None = None
    fasting: bool | None = None
    lower: Nonnegative | None = None
    upper: Nonnegative | None = None
    reported: Label | None = None

    @property
    def key(self) -> str:
        return self.analyte.strip().lower()

    @model_validator(mode="after")
    def consistent(self) -> Self:
        require(
            (self.comparator in ("missing", "not_detected")) == (self.value is None),
            "Specify missing or not_detected explicitly for null results",
        )
        if self.collected_at:
            datetime.fromisoformat(self.collected_at)
        if self.lower is not None and self.upper is not None:
            require(self.lower <= self.upper, "Reversed reference interval")
        return self


class Conversion(LabValue):
    target: Label


class Normalized(Contract):
    original: LabValue
    value: float | None
    unit: str | None
    comparator: Comparator
    lower: float | None
    upper: float | None
    issue: str | None
    source: str | None
    note: str


_CONVERSION_ISSUES = {
    "missing_unit": "The original unit is missing. Confirm it before converting.",
    "wrong_specimen": "The specimen does not match the selected analyte.",
    "assay_dependent": "There is no universal mass-to-particle conversion for Lp(a).",
    "unknown_analyte": "No conversion is available for this analyte.",
    "incompatible_unit": "The source or target unit is unsupported for this analyte.",
    "outside_scale": "The converted value or reference interval falls outside the supported scale.",
}


def observation_messages(rows: list[Normalized]) -> Data:
    """Summarize conversion outcomes without copying input values or identifiers."""
    warnings = []
    notes = []
    for row in rows:
        if row.issue:
            warnings.append(_CONVERSION_ISSUES[row.issue])
        elif row.note:
            notes.append(row.note)
        if row.comparator in ("missing", "not_detected"):
            warnings.append("A result is missing or not detected. Do not treat it as zero.")
        elif row.comparator != "=":
            warnings.append(
                "Keep the inequality. The reported value is a bound, not an exact measurement."
            )
    return {"_warnings": warnings, "_notes": notes}


def normalize(row: LabValue, target: str) -> Normalized:
    rule = LABS.get(row.key)
    base: Data = dict(
        original=row,
        comparator=row.comparator,
        source=rule.source if rule else None,
        note=rule.note if rule else "",
    )
    conversion = scale(row.key, row.unit or "", target)
    issue = None
    if row.unit is None:
        issue = "missing_unit"
    elif (
        rule
        and row.specimen
        and row.specimen != rule.specimen
        and (rule.specimen, row.specimen) != ("serum", "plasma")
    ):
        issue = "wrong_specimen"
    elif isinstance(conversion, str):
        issue = conversion
    if issue or isinstance(conversion, str):
        return Normalized(**base, value=None, unit=None, lower=None, upper=None, issue=issue)
    values = [None if v is None else conversion.apply(v) for v in (row.value, row.lower, row.upper)]
    if any(v is not None and v < 0 for v in values):
        return Normalized(**base, value=None, unit=None, lower=None, upper=None, issue="outside_scale")
    return Normalized(
        **base, value=values[0], unit=conversion.unit, lower=values[1], upper=values[2], issue=None
    )


@register(
    "lab-conversion",
    "analyte-units",
    LAB_REFS,
    "Convert one laboratory observation and its reference interval. Target is si, conventional or a specific unit. HbA1c uses the NGSP master equation.",
    "Keep inequalities and unavailable results. Check issue before using a number. No universal Lp(a) mass-to-particle conversion.",
    ages=ALL,
    kind=MATH,
    observation=Normalized,
    convertible=bool,
)
def lab_conversion(x: Conversion) -> Data:
    row = LabValue.model_validate(x.model_dump(exclude={"target"}))
    result = normalize(row, x.target)
    return dict(
        **observation_messages([result]),
        observation=result,
        convertible=result.issue is None,
        _missing=[x.analyte] if result.issue or result.value is None else [],
    )


_FAST = {"glucose": ("fasting_glucose_mg_dl", "mg/dL"), "insulin": ("fasting_insulin_uiu_ml", "µIU/mL")}
BINDINGS = {
    "homa1": _FAST,
    "quicki": _FAST,
    "estimated-average-glucose": {"hba1c": ("hba1c_percent", "%")},
    "lipid-panel": {
        "total_cholesterol": ("total_cholesterol_mg_dl", "mg/dL"),
        "hdl_cholesterol": ("hdl_mg_dl", "mg/dL"),
        "triglycerides": ("triglycerides_mg_dl", "mg/dL"),
    },
    "phenoage": {
        "glucose": ("glucose_mmol_l", "mmol/L"),
        "albumin": ("albumin_g_l", "g/L"),
        "creatinine": ("creatinine_umol_l", "µmol/L"),
        "crp": ("crp_mg_dl", "mg/dL"),
        "lymphocytes_percent": ("lymphocytes_percent", "%"),
        "mcv": ("mcv_fl", "fL"),
        "rdw_cv": ("rdw_percent", "%"),
        "alkaline_phosphatase": ("alkaline_phosphatase_u_l", "U/L"),
        "wbc": ("wbc_10e9_l", "10^9/L"),
    },
}


def audit(measurements: list[LabValue]) -> list[str]:
    """Report inconsistencies without fixing, inferring, or replacing any measurement."""
    issues = []
    seen: dict[str, Normalized] = {}
    for key in ("collected_at", "sample_id", "fasting"):
        if len({getattr(r, key) for r in measurements} - {None}) > 1:
            issues.append("conflicting_" + key)
    for i, m in enumerate(measurements):
        if m.reported and "," in m.reported:
            issues.append(f"{i}:ambiguous_separator")
        if m.reported and m.value is not None and "," not in m.reported:
            try:
                if float(m.reported) != m.value:
                    issues.append(f"{i}:transcription_mismatch")
            except ValueError:
                issues.append(f"{i}:unparsed_number")
        r = normalize(m, "conventional")
        if m.key in seen:
            old = seen[m.key]
            code = "duplicate" if (r.value, r.comparator) == (old.value, old.comparator) else "conflict"
            issues.append(code + ":" + m.key)
        seen[m.key] = r
        if (
            r.value is not None
            and r.comparator == "="
            and m.key in ("hematocrit", "rdw_cv", "lymphocytes_percent")
            and r.value > 100
        ):
            issues.append(f"{i}:invalid_percent")
    if len(measurements) > 1 and not (
        all(r.sample_id for r in measurements)
        or all(r.collected_at and len(r.collected_at) > 10 for r in measurements)
    ):
        issues.append("unconfirmed_draw")
    if issues:
        return issues
    vals = {k: v.value for k, v in seen.items() if v.value is not None and v.comparator == "="}
    for a, b, c in (
        ("total_cholesterol", "hdl_cholesterol", "non_hdl_cholesterol"),
        ("total_protein", "albumin", "globulin"),
        ("tibc", "iron", "uibc"),
    ):
        if a in vals and b in vals and vals[a] < vals[b]:
            issues.append("negative_difference:" + a)
        if {a, b, c} <= vals.keys() and not isclose(
            vals[a] - vals[b], vals[c], rel_tol=1e-12, abs_tol=1e-12
        ):
            issues.append("check_rounding_or_values:" + c)
    return issues


class Panel(Contract):
    measurements: Annotated[list[LabValue], Field(min_length=1, max_length=128)]
    target: Target = "si"
    age_years: Annotated[float, Field(ge=0, lt=125)] | None = None
    # Keep this panel's published enum order distinct from LipidPanel. Python
    # 3.12 and 3.13 can reuse equal Literal unions with different ordering.
    equation: Annotated[Literal["friedewald", "martin-hopkins", "sampson"], Field()] | None = None


@register(
    "lab-panel",
    "panel-units",
    LAB_REFS + " lab-limits proteins cdc-iron acc-lipids-2026",
    "Normalize a panel or prepare inputs for a specific calculator. Preserve the supplied reference ranges, sample metadata and bounds.",
    "One draw per calculation. Supply collection time or shared sample ID for multi-input calculations. Pass only validated prepared inputs to a calculator.",
    ages=ALL,
    kind=MATH,
    observations=list[Normalized],
    issues=list[str],
    issue_count=int,
    prepared=Data | None,
    converted_count=int,
)
def panel(x: Panel) -> Data:
    mapping = BINDINGS.get(x.target, {})
    require(x.equation is None or x.target == "lipid-panel", "Equation is only applicable to lipids")
    rows = [
        normalize(m, mapping.get(m.key, ("", "si" if mapping else x.target))[1]) for m in x.measurements
    ]
    issues = [f"{i}:{r.issue}" for i, r in enumerate(rows) if r.issue]
    checks = audit(x.measurements)
    issues.extend(checks)
    missing = [f"{i}:{r.original.key}" for i, r in enumerate(rows) if r.value is None]
    prepared: Data | None = None
    if mapping:
        args: Data = {}
        selected = [r for r in rows if r.original.key in mapping]
        for r in selected:
            field = mapping[r.original.key][0]
            if r.comparator != "=":
                issues.append("non_point:" + field)
            if r.value is not None:
                args[field] = r.value
        if x.age_years is not None:
            args["age_years"] = x.age_years
        if x.target in ("homa1", "quicki") or x.equation == "friedewald":
            if not all(r.original.fasting is True for r in selected):
                missing.append("confirmed_fasting")
        if x.target == "lipid-panel":
            require(x.age_years is None, "Age is not a lipid panel input")
            if x.equation:
                args["equation"] = x.equation
                if "triglycerides_mg_dl" not in args:
                    missing.append("triglycerides_mg_dl")
            if selected and all(r.original.fasting is True for r in selected):
                args["fasting"] = True
        spec = REGISTRY[x.target]
        missing.extend(
            k for k, f in spec.request.model_fields.items() if f.is_required() and k not in args
        )
        if not issues and not missing:
            try:
                spec.fn(spec.request.model_validate(args))
                prepared = args
            except (ArithmeticError, ValueError):
                issues.append("outside_method_domain")
    messages = observation_messages(rows)
    if checks:
        messages["_warnings"].append(
            "Panel consistency checks failed. Review result.issues before combining measurements."
        )
    if mapping and prepared is None:
        messages["_warnings"].append(
            "No calculator inputs were prepared. Check result.issues and quality.missing_inputs."
        )
    return dict(
        **messages,
        observations=rows,
        issues=issues,
        issue_count=len(issues),
        prepared=prepared,
        converted_count=sum(r.value is not None for r in rows),
        _missing=missing + issues,
    )
