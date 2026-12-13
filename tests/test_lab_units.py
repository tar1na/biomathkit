import pytest

from biomathkit import calculate
from biomathkit.lab_units import LABS


def convert(name, v, unit, target="si", **kwargs):
    return calculate("lab-conversion", analyte=name, value=v, unit=unit, target=target, **kwargs)[
        "result"
    ]["observation"]


def panel(rows, target="si", **kwargs):
    return calculate("lab-panel", measurements=rows, target=target, **kwargs)


def test_scales():
    for k, r in LABS.items():
        mid = convert(k, 10, r.conventional)
        assert mid["unit"] == r.si
        assert convert(k, mid["value"], mid["unit"], "conventional")["value"] == pytest.approx(10)
    assert convert("hba1c", 48, "mmol/mol", "%")["value"] == pytest.approx(6.54304)
    assert convert("hba1c", 1, "%")["issue"] == "outside_scale"
    for name, value, unit, expected in [
        ("vitamin_d_25oh", 32, "ng/mL", 80),
        ("wbc", 5400, "cells/uL", 5.4),
        ("rbc", 4500000, "/µL", 4.5),
        ("testosterone", 100, "ng/dL", 3.47),
        ("cortisol", 10, "mcg/dL", 276),
        ("free_t4", 1, "ng/dL", 12.87),
        ("free_t3", 2, "pg/mL", 3.08),
        ("estradiol", 100, "pg/mL", 367.1),
        ("urea", 60.0553, "mg/dL", 10),
        ("vitamin_b12", 500, "pg/mL", 369),
        ("folate", 10, "ng/mL", 22.66),
        ("magnesium", 2, "mg/dL", 0.8228),
        ("tsh", 2, "μIU/mL", 2),
        ("alt", 60, "U/L", 1),
        ("apob", 100, "mg/dL", 1),
        ("hematocrit", 45, "%", 0.45),
    ]:
        assert convert(name, value, unit)["value"] == pytest.approx(expected)
    bound = convert("crp", 0.5, "mg/L", "mg/dL", lower=0, upper=2, comparator="<")
    assert (bound["value"], bound["comparator"], bound["upper"]) == (0.05, "<", 0.2)
    assert convert("lpa", 40, "mg/dL", "nmol/L")["issue"] == "assay_dependent"
    assert convert("unknown", 0, "g/L")["issue"] == "unknown_analyte"
    assert convert("insulin", 1, "µIU/mL", "mg")["issue"] == "incompatible_unit"
    assert convert("creatinine", 1, "mg/dL", specimen="urine")["issue"] == "wrong_specimen"
    assert convert("glucose", 90, None)["issue"] == "missing_unit"
    assert convert("glucose", None, "mmol/L", comparator="not_detected")["value"] is None
    with pytest.raises(ValueError):
        convert("glucose", 0, "mg/dL", lower=3, upper=1)
    with pytest.raises(ValueError):
        convert("glucose", None, "mg/dL")


def test_prepare():
    a = dict(analyte="glucose", unit="mmol/L", value=4.995, fasting=True, collected_at="2023-02-01")
    b = dict(analyte="insulin", unit="mIU/L", value=10, fasting=True, collected_at="2023-02-01")
    args = panel([a, b], "homa1", age_years=45)["result"]["prepared"]
    assert calculate("homa1", **args)["result"]["ir"] == pytest.approx(900 / 405)
    for extra in [
        a,
        a | dict(fasting=False),
        a | dict(collected_at="2023-03-01"),
        a | dict(comparator="<"),
    ]:
        assert not panel([a, b, extra], "homa1", age_years=45)["quality"]["complete"]
    assert panel([a | dict(collected_at=None), b], "quicki")["result"]["issues"] == ["unconfirmed_draw"]
    assert "age_years" in panel([a], "homa1")["quality"]["missing_inputs"]
    lipid = [
        dict(analyte=k, unit="mg/dL", value=v, sample_id="A", fasting=True)
        for k, v in zip(
            ["total_cholesterol", "hdl_cholesterol", "triglycerides"], [200, 60, 100], strict=True
        )
    ]
    assert panel(lipid, "lipid-panel", equation="friedewald")["result"]["prepared"]["fasting"]
    assert not panel(lipid[:2], "lipid-panel", equation="sampson")["quality"]["complete"]
    assert panel(lipid[:2], "lipid-panel")["result"]["prepared"]
    assert panel([lipid[0] | dict(value=10), lipid[1]], "lipid-panel")["result"]["issues"] == [
        "negative_difference:total_cholesterol"
    ]
    assert panel([a | dict(unit=None)])["result"]["issues"] == ["0:missing_unit"]
    assert panel([a | dict(unit=None)], "quicki")["result"]["prepared"] is None
    assert panel([lipid[0] | dict(fasting=None)], "lipid-panel")["result"]["prepared"] is None
    assert panel([a, b], "homa1", age_years=12)["result"]["issues"] == ["outside_method_domain"]
