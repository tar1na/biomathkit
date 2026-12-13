"""Fetch the pinned public verification inputs only on explicit request. No records are packaged."""

import argparse
import csv
import hashlib
import json
import re
import tempfile
from datetime import UTC
from decimal import Decimal
from itertools import pairwise
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import openpyxl

from biomathkit import calculate
from biomathkit.core import ROOT
from scripts.retention import DIGEST, URL, normalize

USDA = "https://www.ars.usda.gov/ARSUserFiles/80400530/apps/2021-2023%20FNDDS%20At%20A%20Glance%20-%20"
N5 = "https://storage.googleapis.com/nutrition5k_dataset/nutrition5k_dataset/"
INPUTS = {
    "retn06.txt": (URL, DIGEST),
    "portions.xlsx": (
        USDA + "Portions%20and%20Weights.xlsx",
        "f0f34892cf4d9f1ca997344814acd9d3dfef11ce827a46abda02f46988bcf0b7",
    ),
    "nutrients.xlsx": (
        USDA + "FNDDS%20Nutrient%20Values.xlsx",
        "518ea282df6e9dc949cbcfff0e95d458ae479ce7b19244fd36e66457939ea77a",
    ),
    "rgb_test_ids.txt": (
        N5 + "dish_ids/splits/rgb_test_ids.txt",
        "560ff0eedb1a2027c21f5da3a4c38a53fa201c87d108e76b11cceaa1d956ac8e",
    ),
    "dish_metadata_cafe1.csv": (
        N5 + "metadata/dish_metadata_cafe1.csv",
        "881df31f27c2343d0ce219964527e0796f6ddadd60701ce6840fa801e8c2a960",
    ),
    "sleep.csv": (
        "https://raw.githubusercontent.com/dpwindred/sleepreg/d4a24aa7e3a57197455263b963ca7fe398ceeecb/data/SWSdataExample.csv",
        "f6ba0375b9d6ff2693446214e6b8f01806252664a60b7f350f5ed935c4b83c84",
    ),
    "hei.zip": (
        "https://epi.grants.cancer.gov/hei/hei2020-score-macro.zip",
        "e6597029b494d0fbb480e30f548bb6d4a4c4eb7839117a01921ae61640146fc2",
    ),
}


def sheet(file):
    wb = openpyxl.load_workbook(file, read_only=True, data_only=True)
    rows = wb.worksheets[0].values
    for row in rows:
        if row[0] == "Food code":
            break
    yield from (row for row in rows if row[0] is not None)
    wb.close()


def portions(root):
    kcal = {r[0]: r[4] for r in sheet(root / "nutrients.xlsx")}
    errors = []
    for row in sheet(root / "portions.xlsx"):
        key, weight = row[0], row[6]
        if weight <= 0 or key not in kcal:
            continue
        actual = calculate(
            "food-portion", basis="per_100g", weight_g=weight, nutrients={"energy_kcal": kcal[key]}
        )["result"]["amounts"]["energy_kcal"]
        expected = Decimal(str(kcal[key])) * Decimal(str(weight)) / 100
        errors.append(abs(actual - float(expected)))
    assert len(errors) == 22043 and max(errors) < 1e-8
    return dict(pairs=len(errors), max_error_kcal=max(errors))


def dishes(root):
    ids = set((root / "rgb_test_ids.txt").read_text().split())
    results = []
    discrepancies = 0
    fields = ["energy_kcal", "fat_g", "total_carbohydrate_g", "protein_g"]
    with (root / "dish_metadata_cafe1.csv").open(newline="") as stream:
        for row in csv.reader(stream):
            if row[0] not in ids:
                continue
            entries = [
                dict(
                    id=str(n),
                    basis="consumed",
                    weight_g=float(row[n + 2]),
                    nutrients=dict(zip(fields, map(float, row[n + 3 : n + 7]), strict=True)),
                )
                for n in range(6, len(row), 7)
            ]
            out = calculate("meal-nutrients", items=entries)["result"]
            discrepancies += abs(out["weight_g"] - float(row[2])) > 1
            results.append(
                [
                    abs(out["amounts"][f] - float(row[n]))
                    for f, n in zip(fields, [1, 3, 4, 5], strict=True)
                ]
            )
    errors = dict(zip(fields, map(max, zip(*results, strict=True)), strict=True))
    assert len(results) == len(ids) == 709 and max(errors.values()) < 0.001
    return dict(dishes=len(ids), max_error=errors, mass_discrepancies_over_1g=discrepancies)


def sleep(root):
    # Reconstruct the UTC 10-second example and mask noon blocks with >6h nonwear.
    with (root / "sleep.csv").open(newline="") as stream:
        events = [(s, int(t)) for s, t in csv.reader(stream)]
    first = events[0][1]
    states = "".join(
        ("?" if state == "NA" else state) * ((b - a) // 10) for (state, a), (_, b) in pairwise(events)
    )
    from collections import Counter
    from datetime import datetime

    blocks = [(first + 10 * i - 43201) // 86400 for i in range(len(states))]
    nonwear = Counter(blocks[i] for i, v in enumerate(states) if v == "?")
    masked = "".join("?" if nonwear[blocks[i]] > 2160 else v for i, v in enumerate(states))
    result = calculate(
        "sleep-regularity-index",
        start=datetime.fromtimestamp(first, UTC).isoformat(),
        epoch_seconds=10,
        states=masked,
    )["result"]
    assert result["matched_pairs"] == 40350 and result["valid_pairs"] == 42378
    assert abs(result["score"] - 90.42899617726178) < 1e-10
    return result


def hei(root):
    """Read numeric knots only from the NCI scoring macro. Use a separate decimal calculation."""
    with ZipFile(root / "hei.zip") as z:
        sas = z.read("hei2020.score.macro.sas").decode("latin1")
    targets = [
        (Decimal(a), Decimal(b)) for a, b in re.findall(r"HEI2020_\w+=(\d+)\*\(\w+/(\d+\.\d+)\)", sas)
    ]
    knots = {k: Decimal(v) for k, v in re.findall(r"([A-Z]+(?:MIN|MAX))=(\d+(?:\.\d+)?);", sas)}
    fields = "fruit_cups whole_fruit_cups vegetable_cups greens_beans_cups whole_grains_oz dairy_cups protein_foods_oz seafood_plants_oz".split()
    assert len(targets) == 8
    errors = []
    for i in range(41):
        share = Decimal(i) / 20
        kcal = Decimal(1200 + 30 * i)
        args = {
            k: float(target * share * kcal / 1000)
            for k, (_, target) in zip(fields, targets, strict=True)
        }
        score = sum(w * min(share, 1) for w, _ in targets)

        def down(name, density):
            return 10 * max(
                0, min(1, (knots[name + "MAX"] - density) / (knots[name + "MAX"] - knots[name + "MIN"]))
            )

        ratio = share * Decimal("1.2")
        score += 10 - down("FAR", ratio)
        score += (
            down("RG", share * 3)
            + down("SOD", share * 2)
            + down("ADDSUG", share * 15)
            + down("SFAT", share * 10)
        )
        actual = calculate(
            "healthy-eating-index",
            age_years=35,
            energy_kcal=float(kcal),
            **args,
            refined_grains_oz=float(share * 3 * kcal / 1000),
            sodium_mg=float(share * 2 * kcal),
            added_sugar_g=float(share * 15 * kcal / 400),
            saturated_fat_g=float(share * 10 * kcal / 900),
            unsaturated_fat_g=float(ratio * share * 10 * kcal / 900),
        )["result"]["score"]
        errors.append(abs(actual - float(score)))
    assert max(errors) < 1e-9
    return {"profiles": len(errors), "max_score_error": max(errors)}


def main():
    if not __debug__:
        raise SystemExit("Enable assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--inputs",
        type=Path,
        help="Existing directory with pinned files. Otherwise fetch into temporary storage.",
    )
    opts = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        root = opts.inputs or Path(work)
        for name, (url, sha) in INPUTS.items():
            path = root / name
            if not opts.inputs:
                with urlopen(url, timeout=60) as response:
                    path.write_bytes(response.read(5_000_000))
            if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
                raise ValueError(f"Unrecognized reference file {name}")
        assert normalize(root / "retn06.txt") == (ROOT / "retention.json").read_bytes()
        print(
            json.dumps(
                dict(
                    portions=portions(root), nutrition5k=dishes(root), sleep=sleep(root), hei=hei(root)
                ),
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
