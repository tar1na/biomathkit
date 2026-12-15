"""MedCalc-Bench Verified 1.0.8. No patient notes in trial records."""

import ast
import asyncio
import csv
import os
from pathlib import Path

from .client import GUIDE, conversation
from .runner import run, sha
from .scoring import extract, hit

root = Path(os.environ["MEDCALC_DIR"])
records = root / "trials"
records.mkdir(exist_ok=True)
MODE = os.environ.get("MEDCALC_ARM", "compact")
if MODE not in ("direct", "compact", "specialist"):
    raise ValueError("Invalid arm")


assert (
    sha((root / "test.csv").read_bytes())
    == "9d296b09668d945d7c4ad8136032e984a3a3b8b0a7b046eb0f9f787331d9d97d"
)
assert (
    sha((root / "run.py").read_bytes())
    == "edc1725bceb993340a0ff7474173530e3988b356590d3fb8c97f04d83eedc9ac"
)
# Read the published template as data. Do not run external code or evaluate generated expressions.
fn = next(
    x
    for x in ast.parse((root / "run.py").read_text()).body
    if isinstance(x, ast.FunctionDef) and x.name == "direct_answer"
)
SYSTEM = ast.literal_eval(fn.body[0].value)
TEMPLATE = "".join(
    x.value if isinstance(x, ast.Constant) else "{" + x.value.id + "}" for x in fn.body[1].value.values
)
assert "{note}" in TEMPLATE and "{question}" in TEMPLATE
with (root / "test.csv").open(encoding="utf-8-sig") as file:
    CASES = {int(r["Row Number"]): r for r in csv.DictReader(file)}
assert set(CASES) == set(range(1, 1101))


async def trial(client, http, dep, tools, ins, mode, r):
    note, question, k = r["Patient Note"], r["Question"], int(r["Calculator ID"])
    system = SYSTEM if mode == "direct" else ins + "\n" + GUIDE + "\n" + SYSTEM
    user = TEMPLATE.replace("{question}", question).replace("{note}", note)
    return await conversation(
        client, http, dep, tools, mode, system, user, lambda answer: extract(answer, k)
    )


if __name__ == "__main__":
    asyncio.run(
        run(root, MODE, CASES, SYSTEM, TEMPLATE, sha((root / "test.csv").read_bytes()), trial, hit)
    )
