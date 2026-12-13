import pytest

from biomathkit import calculate
from examples.cases import CASES


def result(k, **changes):
    return calculate(k, **(CASES[k][0] | changes))["result"]


def test_adult_equations():
    # NIDDK sex-specific piecewise tables, distinct from min/max implementation.
    for sex, k in [("female", 0.7), ("male", 0.9)]:
        f = sex == "female"
        for cr in (0.5, k, 1.3):
            factor = 142 * 0.9938**50 * (1.012 if f else 1)
            exponent = (-0.241 if f else -0.302) if cr <= k else -1.2
            assert result("egfr", sex=sex, creatinine_mg_dl=cr)["egfr_ml_min_1_73m2"] == pytest.approx(
                factor * (cr / k) ** exponent
            )
            for cys in (0.6, 0.8, 1.3):
                exponent = (-0.219 if f else -0.144) if cr <= k else -0.544
                expected = (
                    135
                    * 0.9961**50
                    * (0.963 if f else 1)
                    * (cr / k) ** exponent
                    * (cys / 0.8) ** (-0.323 if cys <= 0.8 else -0.778)
                )
                assert result("egfr", sex=sex, creatinine_mg_dl=cr, cystatin_c_mg_l=cys)[
                    "egfr_ml_min_1_73m2"
                ] == pytest.approx(expected)


@pytest.mark.parametrize(
    "sex,age,cr,cys",
    [
        ("female", 1, 36.1 / 1.008**11, 79.9 / 1.004**11),
        ("female", 12, 36.1, 79.9),
        ("female", 17, 36.1 * 1.023**5, 79.9 * 0.974**5),
        ("female", 18, 41.4, 68.3),
        ("male", 11, 39 / 1.008, 87.2 / 1.011**4),
        ("male", 12, 39, 87.2 / 1.011**3),
        ("male", 15, 39 * 1.045**3, 87.2),
        ("male", 17, 39 * 1.045**5, 87.2 * 0.96**2),
        ("male", 25, 50.8, 77.1),
    ],
)
def test_u25(sex, age, cr, cys):
    r = result("egfr-u25", sex=sex, age_years=age, cystatin_c_mg_l=1)
    assert r["egfr_ml_min_1_73m2"] == pytest.approx((2 * cr + cys) / 2)
    assert result(
        "egfr-u25", sex=sex, age_years=age, cystatin_c_mg_l=1, height_cm=None, creatinine_mg_dl=None
    )["egfr_ml_min_1_73m2"] == pytest.approx(cys)


def test_panels():
    assert result("urine-acr")["mg_mmol"] == pytest.approx(24 / 7.072)
    assert result("iron-panel", uibc_ug_dl=None, tibc_ug_dl=320)["saturation_percent"] == 25
    assert result("red-cell-indices")["mchc_g_dl"] == pytest.approx(100 / 3)
    assert result("red-cell-indices")["mch_pg"] == 30
    for p in ({"lymphocytes": 0, "neutrophils": 20}, {"monocytes": 10}):
        assert result("white-cell-differential", percentages=p)["nlr"] is None
    assert result("serum-osmolality", ethanol_mg_dl=46, measured_mosm_kg=None) == dict(
        calculated_mosm_kg=300, gap_mosm_kg=None
    )
    assert result("fib-4", age_years=34)["age_caution"]
    for k in ("anion-gap", "glucose-management-indicator", "apri", "apolipoprotein-ratio"):
        _, field, expected, _ = CASES[k]
        assert result(k)[field] == pytest.approx(expected)


@pytest.mark.parametrize(
    "k,changes",
    [
        ("egfr", dict(age_years=17)),
        ("egfr-u25", dict(age_years=0.99)),
        ("egfr-u25", dict(age_years=25.1)),
        ("egfr-u25", dict(height_cm=None)),
        ("egfr-u25", dict(height_cm=None, creatinine_mg_dl=None)),
        ("iron-panel", dict(tibc_ug_dl=300)),
        ("iron-panel", dict(iron_ug_dl=0, uibc_ug_dl=0)),
        ("urine-acr", dict(creatinine_mg_dl=0)),
        ("protein-panel", dict(total_protein_g_l=42)),
        ("fib-4", dict(acute_illness=True)),
        ("apri", dict(ast_uln_u_l=0)),
        ("white-cell-differential", dict(percentages=dict(neutrophils=70, lymphocytes=31))),
        ("glucose-management-indicator", dict(coverage_percent=69)),
        ("glucose-management-indicator", dict(window_days=13)),
    ],
)
def test_limits(k, changes):
    with pytest.raises(ValueError):
        result(k, **changes)


def test_ngsp_and_bergenstal_display_agreement():
    # https://ngsp.org/convert1.asp, NGSP from 5 through 12 percent.
    for percent, ifcc in enumerate((31, 42, 53, 64, 75, 86, 97, 108), start=5):
        row = calculate("lab-conversion", analyte="hba1c", value=percent, unit="%", target="mmol/mol")[
            "result"
        ]["observation"]
        assert round(row["value"]) == ifcc
        reverse = calculate("lab-conversion", analyte="hba1c", value=ifcc, unit="mmol/mol", target="%")[
            "result"
        ]["observation"]
        assert round(reverse["value"], 1) == percent
    # Bergenstal et al., Diabetes Care 2018, Table 1, DOI 10.2337/dc18-1581.
    expected = (5.7, 6.3, 6.9, 7.5, 8.1, 8.7, 9.3, 9.9, 10.5)
    for glucose, target in zip(range(100, 301, 25), expected, strict=True):
        assert (
            round(result("glucose-management-indicator", mean_sensor_mg_dl=glucose)["gmi_percent"], 1)
            == target
        )
