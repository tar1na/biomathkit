"""Reproduce the USDA Release 6 arithmetic reference, with no food compositions."""

import csv
import hashlib
import io
import json
from pathlib import Path

URL = "https://www.ars.usda.gov/ARSUserFiles/80400535/Data/retn/retn06.txt"
LICENSE = "https://catalog.data.gov/dataset/usda-table-of-nutrient-retention-factors-release-6-2007"
DIGEST = "5b71867f6649e801db3bf88c6cd1887b0673e853d4ba94aa0af2b3c091e983f9"
CODES = {
    "301": "calcium_mg",
    "303": "iron_mg",
    "304": "magnesium_mg",
    "305": "phosphorus_mg",
    "306": "potassium_mg",
    "307": "sodium_mg",
    "309": "zinc_mg",
    "312": "copper_mcg",
    "401": "vitamin_c_mg",
    "404": "thiamin_mg",
    "405": "riboflavin_mg",
    "406": "niacin_mg",
    "415": "vitamin_b6_mg",
    "417": "total_folate_mcg",
    "431": "folic_acid_mcg",
    "432": "food_folate_mcg",
    "421": "choline_mg",
    "418": "vitamin_b12_mcg",
    "318": "vitamin_a_iu",
    "392": "vitamin_a_re_mcg",
    "221": "alcohol_g",
    "321": "beta_carotene_mcg",
    "322": "alpha_carotene_mcg",
    "334": "beta_cryptoxanthin_mcg",
    "337": "lycopene_mcg",
    "338": "lutein_zeaxanthin_mcg",
}


def normalize(source: Path) -> bytes:
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unexpected USDA release")
    output = {}
    for code, _, name, no, _, pct, _date in csv.reader(
        io.StringIO(data.decode("latin1")), delimiter="^", quotechar="~"
    ):
        record = output.setdefault(code, dict(label=name, factors={}))
        key = CODES[no]
        if record["label"] != name or key in record["factors"]:
            raise ValueError(code)
        if pct:
            record["factors"][key] = int(pct) / 100
    return (json.dumps(output, sort_keys=True, separators=(",", ":")) + "\n").encode()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    args.destination.write_bytes(normalize(args.source))
