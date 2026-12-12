"""Rebuild normalized reference tables from the archived original downloads.
Use scripts.prepare_data for a verified private import.
"""

import csv
import hashlib
import json
import sys
from pathlib import Path

import pyreadr
from bs4 import BeautifulSoup

root = Path(sys.argv[1])
dest = Path(sys.argv[2])
files = {}


def export(filename, rows, sources):
    file = dest / filename
    file.write_text(json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")
    files[filename] = {"sha256": hashlib.sha256(file.read_bytes()).hexdigest(), "sources": sources}


base = "https://raw.githubusercontent.com/"
for stem in ["bmi", "hc", "len", "wei", "wfl", "wfh", "bfa", "hfa", "wfa", "cdc"]:
    if stem == "cdc" and "--include-cdc" not in sys.argv[3:]:
        continue
    plus = stem in ("bfa", "hfa", "wfa")
    cdc = stem == "cdc"
    name = "cdc.csv" if cdc else stem + ("who2007.txt" if plus else "anthro.txt")
    source = (
        "https://www.cdc.gov/growthcharts/data/extended-bmi/bmi-age-2022.csv"
        if cdc
        else base
        + "WorldHealthOrganization/anthro"
        + ("plus" if plus else "")
        + (
            "/7cfcdb39026e9a55de55732bc3cf14c82261bcf7/"
            if plus
            else "/b776d8a12b1c97369c748b561159fd2ec4f4db58/"
        )
        + "data-raw/growthstandards/"
        + name
    )
    rows = {"male": [], "female": []}
    with (root / name).open(encoding="utf-8-sig") as f:
        reader = csv.reader(f, delimiter="," if cdc else "\t")
        next(reader)
        for row in reader:
            if row:
                rows[{"1": "male", "2": "female"}[row[0]]].append(
                    list(map(float, row[1 : 6 if cdc else 5]))
                )
    assert len(rows["male"]) == len(rows["female"]) > 50
    export(stem + ".json", rows, [source])

bp = {}
df = pyreadr.read_r(str(root / "bp.rda"))["flynn2017"]
for male, months, height, centile, sys_bp, dia_bp in df.itertuples(index=False, name=None):
    if centile in (90, 95) and months < 156:
        k = f"{'male' if male else 'female'}/{int(months // 12)}/{int(height)}/{int(centile)}"
        bp[k] = [int(sys_bp), int(dia_bp)]
assert len(bp) == 336, len(bp)
export(
    "aap.json",
    bp,
    [
        base + "cran/pedbp/0f52b99d1a25ae41fd4bc0dbdb560db641d0f107/data/flynn2017.rda",
        "https://doi.org/10.1542/peds.2017-1904",
    ],
)

# Keep the authority's row labels, units and EAR/AI/UL distinctions.
groups = {3: "infant0", 4: "infant7", 6: "child1", 7: "child4"}
for offset, sex in [(9, "male"), (16, "female"), (23, "pregnant"), (27, "lactating")]:
    for j, start in enumerate([9, 14, 19, 31, 51, 71] if offset < 23 else [14, 19, 31]):
        groups[offset + j] = sex + str(start)
data = {g: {} for g in groups.values()}
sources = []
for slug in ("vitamins", "elements", "macronutrients"):
    sources.append(
        "https://www.canada.ca/en/health-canada/services/food-nutrition/healthy-eating/dietary-reference-intakes/tables/reference-values-"
        + slug
        + ".html"
    )
    for t in BeautifulSoup((root / (slug + ".html")).read_bytes(), "html.parser").select("table"):
        for tag in t.select("sup, tfoot"):
            tag.decompose()
        rows = t.select("tr")
        if len(rows) < 29:
            continue

        def txt(cell):
            return " ".join(cell.stripped_strings).strip().replace("\xa0", " ")

        names = [
            txt(cell) for cell in rows[0].select("th,td")[1:] for _ in range(int(cell.get("colspan", 1)))
        ]
        fields = [txt(c) for c in rows[1].select("th,td")]
        for idx, g in groups.items():
            cells = [txt(c) for c in rows[idx].select("th,td")]
            assert len(cells) == len(fields) + 1 == len(names) + 1, (slug, idx, cells)
            has_ear = False
            for n, f, v in zip(names, fields, cells[1:], strict=True):
                if f.startswith("EAR"):
                    has_ear = v != "ND"
                if v in ("ND", "–", "—", ""):
                    continue
                label = f.replace("RDA/AI", "RDA" if has_ear else "AI")
                if n == "Folate μg/day (DFE)" and label == "UL":
                    label = "UL μg/day synthetic folic acid"
                if n.startswith("Magnesium") and label == "UL":
                    label = "UL supplemental only"
                data[g].setdefault(n, {})[label] = float(v.replace(",", "").replace(" ", ""))
export("dri.json", data, sources)
(dest / "manifest.json").write_text(json.dumps(files, indent=2, sort_keys=True) + "\n")
