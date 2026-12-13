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
    a = dict(
        analyte="glucose", unit="mmol/L", value=4.995, fasting=True, collected_at="2023-02-01T10:00:00Z"
    )
    b = dict(
        analyte="insulin", unit="mIU/L", value=10, fasting=True, collected_at="2023-02-01T10:00:00Z"
    )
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


def test_affine_boundary_and_discovery():
    ngsp = LABS["hba1c"]
    assert ngsp.direction == "si_to_conventional" and ngsp.offset == 2.152
    assert convert("hba1c", 2.152, "%")["value"] == 0
    assert convert("hba1c", 0, "mmol/mol", "%")["value"] == 2.152
    assert convert("creatinine", 88.4, "umol/L", "mg/dL")["value"] == 1
    assert convert("crp", 0.3, "mg/dl")["issue"] == "incompatible_unit"


def test_prepare_longitudinal_and_lipids():
    paired = [
        dict(analyte=k, unit=u, value=v, sample_id="A")
        for k, u, v in [
            ("albumin", "g/dL", 4.4),
            ("glucose", "mg/dL", 100),
            ("creatinine", "mg/dL", 1),
            ("crp", "mg/L", 2),
            ("lymphocytes_percent", "%", 32),
            ("mcv", "fL", 90),
            ("rdw_cv", "%", 12),
            ("alkaline_phosphatase", "U/L", 65),
            ("wbc", "cells/µL", 5300),
        ]
    ]
    args = panel(paired, "phenoage", age_years=50)["result"]["prepared"]
    assert args == dict(
        age_years=50,
        albumin_g_l=44,
        glucose_mmol_l=5.55,
        creatinine_umol_l=88.4,
        crp_mg_dl=0.2,
        lymphocytes_percent=32,
        mcv_fl=90,
        rdw_percent=12,
        alkaline_phosphatase_u_l=65,
        wbc_10e9_l=5.3,
    )
    paired[3].update(comparator="<")
    assert panel(paired, "phenoage", age_years=50)["result"]["prepared"] is None
    hba = panel(
        [dict(analyte="hba1c", value=48, unit="mmol/mol")], "estimated-average-glucose", age_years=44
    )
    assert hba["result"]["prepared"]["hba1c_percent"] == 6.54304
    lipids = [
        dict(analyte=k, value=v, unit=u, fasting=True, sample_id="A")
        for k, v, u in [
            ("total_cholesterol", 5.172, "mmol/L"),
            ("hdl_cholesterol", 50, "mg/dL"),
            ("triglycerides", 1.129, "mmol/L"),
        ]
    ]
    request = panel(lipids, "lipid-panel", equation="friedewald")["result"]["prepared"]
    assert calculate("lipid-panel", **request)["result"]["ldl_mg_dl"] == 130
    assert panel([r | dict(sample_id=None, collected_at="2025-01-01") for r in lipids], "lipid-panel")[
        "result"
    ]["issues"] == ["unconfirmed_draw"]
