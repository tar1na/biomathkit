"""Rescore local trials. No notes, free-form generations or patient values are exported."""

import argparse
import csv
import hashlib
import json
import os
from collections import Counter
from pathlib import Path
from statistics import median

from . import wellness
from .mapdata import METHODS, PREVENTIVE, SPECIALIST

ROOT = Path(__file__).resolve().parents[2]
MED = "MedCalc"
WELL = "Wellness"
ARMS = {MED: ["direct", "compact", "specialist"], WELL: ["direct", "wellness"]}
LABEL = {
    "direct": "AI alone",
    "compact": "Compact MCP",
    "specialist": "Compact + specialist",
    "wellness": "Compact MCP",
}


def read_trial(root, i, arm, hit, q, methods, source):
    r = json.loads((root / "trials" / f"{i:04d}-{arm}.json").read_bytes())
    if (
        r.get("source", None if source in (wellness.AUDIT_SHA, wellness.OBSERVED_SHA) else source)
        != source
    ):
        raise ValueError("Trial and question set do not match")
    if (r["row"], r["mode"], r["correct"]) != (i, arm, hit(q, r["value"])):
        raise ValueError((i, arm))
    called = [c["method"] for c in r["calls"] if c["method"]]
    return dict(
        correct=r["correct"],
        stop=r.get("stopped") or "",
        error=r["error"] or "",
        answered=r["value"] is not None,
        methods=" ".join(called),
        matched=bool(set(called) & set(methods)),
        calls=len(r["calls"]),
        rejected=sum(not c["ok"] for c in r["calls"]),
        repeated=r.get("repeated", 0),
        seconds=r["seconds"],
        tokens=r["prompt_tokens"] + r["completion_tokens"],
    )


def collect(prior=None):
    from . import medcalc

    previous = {}
    if prior:
        with prior.open(encoding="utf-8-sig") as f:
            previous = {int(r["row"]): r for r in csv.DictReader(f)}
        if previous.keys() != medcalc.CASES.keys():
            raise ValueError("Different baseline")
    rows = []
    deployments = set()
    well_dir = Path(os.environ["WELLNESS_DIR"])
    digest = json.loads((well_dir / "direct-protocol.json").read_bytes())["source"]
    well_rows = wellness.dataset(digest)
    prompts = (
        {wellness.ORIGINAL_SYSTEM, wellness.SYSTEM}
        if digest == wellness.OBSERVED_SHA
        else {wellness.LEGACY_SYSTEM}
    )
    for study, source, cases, hit, root in [
        (
            MED,
            medcalc.sha((medcalc.root / "test.csv").read_bytes()),
            medcalc.CASES,
            medcalc.hit,
            medcalc.root,
        ),
        (
            WELL,
            digest,
            well_rows,
            wellness.hit,
            well_dir,
        ),
    ]:
        protocols = []
        for arm in ARMS[study]:
            pin = json.loads((root / f"{arm}-protocol.json").read_bytes())
            deployments.add(pin["deployment_hash"])
            if pin["source"] != source or (pin["temperature"], pin["max_tokens"]) != (0, 4096):
                raise ValueError("Protocol mismatch")
            if study == WELL and (pin["system"] not in prompts or pin["template"] != "{question}"):
                raise ValueError("Unexpected wellness prompt")
            protocols.append((pin["system"], pin["template"]))
        if len(set(protocols)) != 1:
            raise ValueError("Different base prompts")
        for i, q in cases.items():
            old = {}
            if study == MED:
                k = int(q["Calculator ID"])
                name = q["Calculator Name"]
                group = next(
                    (
                        label
                        for label, group in [
                            ("Previous coverage", METHODS),
                            ("New standard", PREVENTIVE),
                            ("Specialist", SPECIALIST),
                        ]
                        if k in group
                    ),
                    "Outside catalog",
                )
                methods = (METHODS | PREVENTIVE | SPECIALIST).get(k, ())
                if prior:
                    prev = previous[i]
                    if int(prev["calc"]) != k:
                        raise ValueError("Prior question mismatch")
                    old = {arm: prev[arm] == "True" for arm in ("direct", "compact")}
            else:
                name = q["question"]
                methods = (q["calculator"],)
                group = q["group"]
            results = {arm: read_trial(root, i, arm, hit, q, methods, source) for arm in ARMS[study]}
            rows.append(
                dict(
                    id=study[0] + str(i).zfill(3),
                    study=study,
                    edition=wellness.EDITIONS[digest][0] if study == WELL else "1.0.8",
                    group=group,
                    name=name,
                    target=" / ".join(methods),
                    evidence=q.get("evidence", ""),
                    previous=old,
                    results=results,
                )
            )
    if len(deployments) != 1 or len(rows) != 1600:
        raise ValueError("Different deployments or incomplete data")
    return rows


def metrics(rows, arm):
    answer = [r["results"][arm] for r in rows]
    n = len(rows)
    wins = sum(r["correct"] for r in answer)
    gains = sum(
        r["correct"] and not q["results"]["direct"]["correct"] for r, q in zip(answer, rows, strict=True)
    )
    losses = sum(
        not r["correct"] and q["results"]["direct"]["correct"] for r, q in zip(answer, rows, strict=True)
    )
    stops = Counter(r["stop"] for r in answer if r["stop"])
    prior = [r["previous"][arm] for r in rows if arm in r["previous"]]
    return dict(
        n=n,
        correct=wins,
        accuracy=round(100 * wins / n, 2),
        gains=gains,
        losses=losses,
        answered=sum(r["answered"] for r in answer),
        stops=sum(stops.values()),
        reasons=dict(stops),
        invalid=sum(bool(r["error"]) for r in answer),
        matching_method=sum(r["matched"] for r in answer),
        successful_calculation=sum(bool(r["methods"]) for r in answer),
        rejected_calls=sum(r["rejected"] for r in answer),
        calls=sum(r["calls"] for r in answer),
        repeats=sum(r["repeated"] for r in answer),
        median_seconds=median(r["seconds"] for r in answer),
        tokens=sum(r["tokens"] for r in answer),
        prior_correct=sum(prior) if prior else None,
    )


def summaries(rows):
    for study, arms in ARMS.items():
        subset = [r for r in rows if r["study"] == study]
        groups = {"All": subset}
        if study == MED:
            groups["Standard families"] = [
                r for r in subset if r["group"] in ("Previous coverage", "New standard")
            ]
            groups["Expanded families"] = [r for r in subset if r["target"]]
        elif subset[0]["edition"] == "v3":
            for kind in ("published_pair", "derived", "status"):
                groups[kind] = [r for r in subset if r["evidence"] == kind]
        for key in ("group", "name" if study == MED else "target"):
            for tag in sorted({r[key] for r in subset}):
                groups[tag] = [r for r in subset if r[key] == tag]
        for tag, group in groups.items():
            yield dict(
                study=study,
                edition=subset[0]["edition"],
                group=tag,
                arms={arm: metrics(group, arm) for arm in arms},
            )


def render(rows, stats):
    docs = ROOT / "docs"
    template = Path(__file__).with_name("report.html").read_text()
    content = json.dumps(
        dict(rows=rows, stats=stats, arms=ARMS, labels=LABEL), ensure_ascii=False, separators=(",", ":")
    ).replace("<", "\\u003c")
    edition = next(r["edition"] for r in rows if r["study"] == WELL)
    note = (
        "Edition 3 uses published data. The 45 paired conversions require the published rounded number. The other numeric keys are calculated from the displayed inputs. Do not compare scores across editions."
        if edition == "v3"
        else "The 500 wellness questions are variations of 45 synthetic templates."
    )
    for key, value in [
        ("EDITION", edition),
        ("NOTE", note),
        ("STYLE", (docs / "controls.css").read_text()),
        ("LICENSE", (docs / "controls-licenses.txt").read_text().replace("--", "—")),
        ("DATA", content),
        ("SCRIPT", (docs / "controls.js").read_text()),
    ]:
        template = template.replace("@@" + key + "@@", value)
    return template


def export(rows, out):
    out.mkdir(exist_ok=True, parents=True)
    stats = list(summaries(rows))
    (out / "scores.json").write_text(json.dumps(stats, indent=2, ensure_ascii=False) + "\n")
    with (out / "paired.csv").open("w", newline="", encoding="utf-8") as f:
        writer = None
        for r in rows:
            for arm, values in r["results"].items():
                row = dict(
                    id=r["id"],
                    edition=r["edition"],
                    evidence=r["evidence"],
                    study=r["study"],
                    group=r["group"],
                    target=r["target"],
                    arm=arm,
                    **values,
                    prior_correct=r["previous"].get(arm),
                )
                if writer is None:
                    writer = csv.DictWriter(f, fieldnames=row)
                    writer.writeheader()
                writer.writerow(row)
    (out / "index.html").write_text(render(rows, stats))
    files = ["index.html", "scores.json", "paired.csv"]
    (out / "SHA256SUMS").write_text(
        "".join(hashlib.sha256((out / k).read_bytes()).hexdigest() + "  " + k + "\n" for k in files)
    )
    for s in stats:
        if s["group"] in (
            "All",
            "Standard families",
            "Expanded families",
            "Previous coverage",
            "New standard",
            "Specialist",
            "Outside catalog",
        ):
            print(
                s["study"],
                s["group"],
                [
                    (a, b["n"], b["correct"], b["stops"], b["gains"], b["losses"])
                    for a, b in s["arms"].items()
                ],
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("destination", type=Path)
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    export(collect(args.previous), args.destination)
