"""Reproduce third-party lab comparisons. uv run --with pandas python -m scripts.verify_labs"""

import argparse
import hashlib
from math import isclose
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

import pandas as pd

from biomathkit import calculate
from biomathkit.lab_units import LABS, Scale, scale

FILES = {
    "CBC_L": (2021, "4405da2a5899dcd11e3ef4dbec0b4d2fca6d736a3efa7a85afee668baa95923f"),
    "BIOPRO_L": (2021, "912b345aad6b71d53a3bc299a7f3bb0d5530e9fa5b6e76d2d00103979861a476"),
    "TRIGLY_E": (2007, "59b5e7d9d15e003c6892893052a1820851c744fffa091f637c3b8881bab1e85e"),
    "ALB_CR_L": (2021, "6f34b5fec046488bea4d4fd1af3b0ce79be47c69bfb5ad251f4206ec9146815f"),
    "FETIB_J": (2017, "c9d2c1de16a88f36468696d2e4394f34ee0e52b97540e2715a9530ab38d32deb"),
}
# Maximum half of one reported unit in the last place in each XPT column.
CHEMISTRY = {
    "AL": ("albumin", 0),
    "BU": ("bun", 0.05),
    "CR": ("creatinine", 0.005),
    "GB": ("globulin", 0),
    "GL": ("glucose", 0.5),
    "IR": ("iron", 0.5),
    "PH": ("phosphorus", 0.005),
    "TB": ("total_bilirubin", 0.005),
    "CA": ("calcium", 0.05),
    "TP": ("total_protein", 0),
    "UA": ("uric_acid", 0.05),
}


def read(name, root, download):
    year, digest = FILES[name]
    path = root / (name + ".xpt")
    if download:
        with urlopen(
            f"https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/{year}/DataFiles/{name}.xpt", timeout=60
        ) as response:
            path.write_bytes(response.read())
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{name} checksum failed")
    return pd.read_sas(path)


def compare(label, frame, cols, fn, tolerance):
    rows = frame[list(cols)].dropna()
    errors = [abs(fn(*r[:-1]) - r[-1]) for r in rows.itertuples(index=False, name=None)]
    if not errors or not all(err <= tolerance + 1e-10 for err in errors):
        raise ValueError(f"{label} mismatch, max {max(errors, default=None)}")
    print(f"{label}: {len(errors)} pairs, maximum absolute difference {max(errors):.8g}")
    return len(errors)


def run(root, download, units_only):
    chem = read("BIOPRO_L", root, download)
    lipids = read("TRIGLY_E", root, download)
    total = 0
    # Match the NHANES cycle whose documented lipids use our factors.
    for frame, cols, name, tol in [
        *((chem, ("LBXS" + key, "LBDS" + key + "SI"), name, t) for key, (name, t) in CHEMISTRY.items()),
        (lipids, ("LBXTR", "LBDTRSI"), "triglycerides", 0.0005),
        (lipids, ("LBDLDL", "LBDLDLSI"), "ldl_cholesterol", 0.0005),
    ]:
        conv = scale(name, LABS[name].conventional, "si")
        if not isinstance(conv, Scale):
            raise ValueError(name)
        total += compare(name, frame, cols, conv.apply, tol)
    print("Conversion pairs", total)
    if units_only:
        return
    cbc = read("CBC_L", root, download)
    count = 0
    for name, pct, num in [
        ("neutrophils", "NE", "NE"),
        ("lymphocytes", "LY", "LYM"),
        ("monocytes", "MO", "MO"),
        ("eosinophils", "EO", "EO"),
        ("basophils", "BA", "BA"),
    ]:
        count += compare(
            name,
            cbc,
            ("LBXWBCSI", "LBX" + pct + "PCT", "LBD" + num + "NO"),
            lambda n, p, key=name: calculate(
                "white-cell-differential", wbc_10e9_l=n, percentages={key: p}
            )["result"]["absolute_10e9_l"][key],
            0.05,
        )
    print("White cell comparisons", count)
    # Instrument indices can use more precise inputs. Report raw differences and
    # compare the intervals implied by the published resolutions independently.
    columns = ["LBXRBCSI", "LBXHGB", "LBXHCT", "LBXMCVSI", "LBXMCHSI", "LBXMC"]
    residuals = {"mcv_fl": [], "mch_pg": [], "mchc_g_dl": []}
    outside = dict.fromkeys(residuals, 0)
    for rbc, hb, hct, mcv, mch, mchc in cbc[columns].dropna().itertuples(index=False, name=None):
        indices = calculate(
            "red-cell-indices", rbc_10e12_l=rbc, hemoglobin_g_dl=hb, hematocrit_percent=hct
        )["result"]
        for key, reported, n, d, s, precision in [
            ("mcv_fl", mcv, hct, rbc, 10, 0.005),
            ("mch_pg", mch, hb, rbc, 10, 0.005),
            ("mchc_g_dl", mchc, hb, hct, 100, 0.05),
        ]:
            if not isclose(indices[key] / s * d, n, rel_tol=1e-12):
                raise ValueError(f"{key} does not reproduce the source identity")
            residuals[key].append(abs(indices[key] - reported))
            if not (
                s * (n - 0.05) / (d + precision) - 0.05
                <= reported
                <= s * (n + 0.05) / (d - precision) + 0.05
            ):
                outside[key] += 1
    print(
        "Red cell index differences",
        {k: (len(v), max(v)) for k, v in residuals.items()},
        "outside rounding intervals",
        outside,
    )
    urine = read("ALB_CR_L", root, download)
    iron = read("FETIB_J", root, download)
    compare(
        "uacr",
        urine,
        ("URXUMA", "URXUCR", "URDACT"),
        lambda a, c: calculate("urine-acr", albumin_mg_l=a, creatinine_mg_dl=c)["result"]["mg_g"],
        0.005,
    )
    compare(
        "tibc",
        iron,
        ("LBXIRN", "LBXUIB", "LBDTIB"),
        lambda i, u: calculate("iron-panel", iron_ug_dl=i, uibc_ug_dl=u)["result"]["tibc_ug_dl"],
        0,
    )
    compare(
        "saturation",
        iron,
        ("LBXIRN", "LBDTIB", "LBDPCT"),
        lambda i, t: calculate("iron-panel", iron_ug_dl=i, tibc_ug_dl=t)["result"]["saturation_percent"],
        0.5,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("--units-only", action="store_true")
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        run(args.inputs or Path(tmp), args.inputs is None, args.units_only)
