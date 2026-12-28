from math import exp, expm1, log, pi, sqrt
from statistics import stdev
from typing import Annotated, Literal

from pydantic import Field

from ..core import Adult, Contract, Data, Height, Percent, Positive, Sex, Weight, require, table
from ..registry import register


class Pressure(Contract):
    age_years: Annotated[int, Field(ge=1, lt=125)]
    systolic_mmhg: Annotated[int, Field(gt=0, le=350)]
    diastolic_mmhg: Annotated[int, Field(gt=0, le=250)]
    sex: Sex | None = None
    height_percentile: Literal[5, 10, 25, 50, 75, 90, 95] | None = None


@register(
    "blood-pressure",
    "bp-category",
    "aap-2017 aha-2025",
    "Classify by the higher systolic or diastolic band. Before 13 use AAP Tables 3–5.",
    "Single reading only. Ages 1–12 require a local aap.json, sex and a published height percentile column.",
    ages=(1, 125),
    category=str,
    guideline=str,
)
def blood_pressure(x: Pressure) -> Data:
    s, d = x.systolic_mmhg, x.diastolic_mmhg
    require(s > d, "Check pressure order")
    elevated, stage1, stage2 = (120, 80), (130, 80), (140, 90)
    if x.age_years < 13:
        require(
            x.height_percentile is not None and x.sex is not None, "Height percentile and sex required"
        )
        key = f"{x.sex}/{x.age_years}/{x.height_percentile}/"
        a, b = table("aap")[key + "90"]
        c, e = table("aap")[key + "95"]
        elevated = (min(120, a), b)
        stage1 = (min(130, c), min(80, e))
        stage2 = (min(140, c + 12), min(90, e + 12))
    else:
        require(x.height_percentile is None and x.sex is None, "Age 13+ uses fixed thresholds")
    category = "normal"
    for (sys, dia), label in [(elevated, "elevated"), (stage1, "stage_1"), (stage2, "stage_2")]:
        if s >= sys or d >= dia:
            category = label
    if x.age_years >= 18 and (s > 180 or d > 120):
        category = "severe"
    return dict(category=category, guideline="aap-2017" if x.age_years < 18 else "aha-2025")


class Intervals(Contract):
    nn_ms: Annotated[list[Annotated[int, Field(gt=0, le=10000)]], Field(min_length=2, max_length=50000)]


@register(
    "heart-rate-variability",
    "time-domain",
    "hrv-1996 pnn50",
    "Sample SD of NN, RMS successive difference, percentage of adjacent differences >50 ms.",
    "Use artifact-corrected normal-to-normal intervals of comparable recording duration.",
    ages=(0, 125),
    rmssd_ms=float,
    sdnn_ms=float,
    pnn50_percent=float,
)
def hrv(x: Intervals) -> Data:
    a = x.nn_ms
    delta = [abs(a[i] - a[i - 1]) for i in range(1, len(a))]
    return dict(
        rmssd_ms=sqrt(sum(d * d for d in delta) / len(delta)),
        sdnn_ms=stdev(a),
        pnn50_percent=100 * sum(d > 50 for d in delta) / len(delta),
    )


class QT(Contract):
    qt_ms: Positive
    rr_ms: Positive


@register(
    "qtc",
    "qt-correction",
    "qtc-comparison",
    "QT / √RR, QT / ∛RR, QT + 154(1 − RR), QT + 1.75(HR − 60). QT in ms and RR in seconds internally.",
    "Rate corrections only. No risk interpretation.",
    ages=(0, 125),
    bazett_ms=float,
    fridericia_ms=float,
    framingham_ms=float,
    hodges_ms=float,
)
def qtc(x: QT) -> Data:
    r = x.rr_ms / 1000
    q = x.qt_ms
    out = dict(
        bazett_ms=q / sqrt(r),
        fridericia_ms=q / r ** (1 / 3),
        framingham_ms=q + 154 * (1 - r),
        hodges_ms=q + 1.75 * (60 / r - 60),
    )
    require(min(out.values()) > 0, "Invalid correction")
    return out


class ABI(Contract):
    left_arm_mmhg: Positive
    right_arm_mmhg: Positive
    dorsalis_pedis_mmhg: Positive
    posterior_tibial_mmhg: Positive


@register(
    "ankle-brachial-index",
    "aha-abi",
    "abi-2012",
    "Higher ankle systolic pressure / higher brachial systolic pressure.",
    "Calculate each leg separately. Requires compressible arteries.",
    ages=(0, 125),
    ratio=float,
)
def abi(x: ABI) -> Data:
    return dict(
        ratio=max(x.dorsalis_pedis_mmhg, x.posterior_tibial_mmhg)
        / max(x.left_arm_mmhg, x.right_arm_mmhg)
    )


class Valve(Contract):
    lvot_diameter_cm: Positive
    lvot_vti_cm: Positive
    aortic_vti_cm: Positive


@register(
    "aortic-valve-area",
    "continuity",
    "ase-2017",
    "π × (LVOT diameter / 2)² × LVOT VTI / aortic VTI",
    "Assumes a circular LVOT and valid Doppler measurements.",
    ages=(0, 125),
    area_cm2=float,
)
def valve(x: Valve) -> Data:
    return dict(area_cm2=pi * (x.lvot_diameter_cm / 2) ** 2 * x.lvot_vti_cm / x.aortic_vti_cm)


class Zone(Contract):
    lower_percent: Percent
    upper_percent: Percent


class ZoneResult(Zone):
    lower_bpm: float
    upper_bpm: float


class Heart(Contract):
    """Supply a single intensity, an ordered list of ranges, or both."""

    age_years: Adult
    basis: Literal["reserve", "maximum"] = "reserve"
    resting_bpm: Positive | None = None
    measured_max_bpm: Positive | None = None
    intensity_percent: Percent | None = None
    zones: Annotated[list[Zone], Field(max_length=20)] = Field(default_factory=list)


@register(
    "target-heart-rate",
    "heart-rate-intensity",
    "tanaka-2001 karvonen aspc-exercise",
    "Maximum = measured or 208 − 0.7 × age. Reserve target = resting + fraction × reserve. Maximum target = fraction × maximum.",
    "Adult estimates. Percent of reserve and percent of maximum are different intensity scales. The caller chooses percentages.",
    version="1.1.0",
    predicted_max_bpm=float,
    maximum_bpm=float,
    maximum_source=Literal["measured", "tanaka"],
    reserve_bpm=float | None,
    basis=Literal["reserve", "maximum"],
    target_bpm=float | None,
    zones=list[ZoneResult],
)
def heart(x: Heart) -> Data:
    predicted = 208 - 0.7 * x.age_years
    maximum = x.measured_max_bpm if x.measured_max_bpm is not None else predicted
    reserve = maximum - x.resting_bpm if x.resting_bpm is not None else None
    require(reserve is None or reserve > 0, "Invalid reserve")
    require(x.basis == "maximum" or reserve is not None, "Reserve requires a resting rate")
    require(x.intensity_percent is not None or bool(x.zones), "Provide intensity or zones")
    offset = x.resting_bpm if x.basis == "reserve" and x.resting_bpm is not None else 0.0

    def bpm(percent: float) -> float:
        return offset + (maximum - offset) * (percent / 100)

    ranges = []
    previous = 0.0
    for zone in x.zones:
        require(previous <= zone.lower_percent < zone.upper_percent, "Order zones without overlap")
        ranges.append(
            ZoneResult(
                **zone.model_dump(), lower_bpm=bpm(zone.lower_percent), upper_bpm=bpm(zone.upper_percent)
            )
        )
        previous = zone.upper_percent
    return dict(
        predicted_max_bpm=predicted,
        maximum_bpm=maximum,
        maximum_source="measured" if x.measured_max_bpm is not None else "tanaka",
        reserve_bpm=reserve,
        basis=x.basis,
        target_bpm=bpm(x.intensity_percent) if x.intensity_percent is not None else None,
        zones=ranges,
    )


class Walk(Contract):
    age_years: Annotated[int, Field(ge=40, le=80)]
    weight_kg: Weight
    height_cm: Height
    sex: Sex
    distance_m: Positive


@register(
    "six-minute-walk",
    "enright-sherrill",
    "enright-1998",
    "Male 7.57H − 5.02A − 1.76W − 309. Female 2.11H − 2.29W − 5.78A + 667.",
    "Healthy reference sample aged 40–80.",
    ages=(40, 81),
    predicted_m=float,
    percent_predicted=float,
)
def walk(x: Walk) -> Data:
    h, a, w = x.height_cm, x.age_years, x.weight_kg
    predicted = (
        7.57 * h - 5.02 * a - 1.76 * w - 309 if x.sex == "male" else 2.11 * h - 2.29 * w - 5.78 * a + 667
    )
    require(predicted > 0, "Regression outside domain")
    return dict(predicted_m=predicted, percent_predicted=100 * x.distance_m / predicted)


class CVD(Contract):
    age_years: Annotated[int, Field(ge=30, le=74)]
    sex: Sex
    systolic_mmhg: Positive
    total_cholesterol_mg_dl: Positive
    hdl_mg_dl: Positive
    bp_treatment: bool
    smoker: bool
    diabetes: bool
    prior_cvd: bool


def _general_cvd(x: CVD) -> tuple[float, float, float]:
    """Ten-year risk in percent, linear predictor and coefficient of log age."""
    require(
        not x.prior_cvd and x.total_cholesterol_mg_dl >= x.hdl_mg_dl, "Outside cohort or invalid lipids"
    )
    if x.sex == "male":
        survival, mean = 0.88936, 23.9802
        coefs = (3.06117, 1.12370, -0.93263, 1.99881 if x.bp_treatment else 1.93303, 0.65451, 0.57367)
    else:
        survival, mean = 0.95012, 26.1931
        coefs = (2.32888, 1.20904, -0.70833, 2.82263 if x.bp_treatment else 2.76157, 0.52873, 0.69154)
    values = (
        log(x.age_years),
        log(x.total_cholesterol_mg_dl),
        log(x.hdl_mg_dl),
        log(x.systolic_mmhg),
        float(x.smoker),
        float(x.diabetes),
    )
    xb = sum(c * v for c, v in zip(coefs, values, strict=True))
    return -100 * expm1(log(survival) * exp(xb - mean)), xb, coefs[0]


@register(
    "framingham-cvd",
    "general-cvd-2008",
    "framingham-2008",
    "10-year risk = 1 − S₀ ^ exp(βX − mean), lipid-based sex-specific coefficients.",
    "Primary prevention in the original age band. General CVD outcome, calibration varies by population.",
    ages=(30, 75),
    ten_year_percent=float,
)
def framingham(x: CVD) -> Data:
    risk, _, _ = _general_cvd(x)
    return dict(ten_year_percent=risk)


@register(
    "framingham-heart-age",
    "framingham-risk-age-2008",
    "framingham-2008 framingham-tables marma-2009 framingham-calibration heart-age-review",
    "Match the continuous ten-year general CVD risk to a same-sex reference with untreated SBP 125 mmHg, total cholesterol 180 and HDL 45 mg/dL, no smoking or diabetes.",
    "Risk communication for ages 30–74 without prior CVD. Report with absolute risk. Calibration varies by population. No physiological age or treatment inference.",
    ages=(30, 75),
    aliases=("heart age", "vascular age", "Framingham risk age"),
    units={"ten_year_percent": "%", "heart_age_years": "years"},
    ten_year_percent=float,
    heart_age_years=int | None,
    age_band=Literal["below_30", "30_to_80", "above_80"],
)
def heart_age(x: CVD) -> Data:
    risk, xb, age_coefficient = _general_cvd(x)
    reference = CVD(
        age_years=x.age_years,
        sex=x.sex,
        systolic_mmhg=125,
        total_cholesterol_mg_dl=180,
        hdl_mg_dl=45,
        bp_treatment=False,
        smoker=False,
        diabetes=False,
        prior_cvd=False,
    )
    _, reference_xb, _ = _general_cvd(reference)
    # Equal linear predictors imply equal event risk. Solve for log age directly
    # to avoid loss of precision from rounded percentages or saturated risks.
    log_age = log(x.age_years) + (xb - reference_xb) / age_coefficient
    warnings = []
    years = None
    if log_age < log(30):
        band = "below_30"
        warnings.append("Report heart age as under 30 years.")
    elif log_age > log(80):
        band = "above_80"
        warnings.append("Report heart age as over 80 years.")
    else:
        band = "30_to_80"
        years = round(exp(log_age))
        if years > 74:
            warnings.append("This equivalent age extends above the model's original age range.")
    return dict(
        ten_year_percent=risk,
        heart_age_years=years,
        age_band=band,
        _warnings=warnings,
        _notes=[
            "Heart age expresses the same ten-year risk in years. It does not measure arterial aging."
        ],
    )
