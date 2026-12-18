"""Generate accessible example charts from the same fixtures as the HTTP guide."""

from datetime import datetime
from html import escape
from pathlib import Path
from statistics import pstdev
from textwrap import wrap

MINT = "#8be2c8"
LIME = "#dbf6a0"
PAPER = "#f4fbfa"
MUTED = "#b5d3cb"
RULE = "#39635d"
CORAL = "#ffb4a2"


def label(x, y, content, size=28, color=PAPER, weight=500, anchor="middle"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}" font-weight="{weight}">{escape(str(content))}</text>'


def line(a, b, c, d, color=RULE, width=2):
    return f'<path d="M {a} {b} L {c} {d}" stroke="{color}" stroke-width="{width}"/>'


def save(path, title, description, chart, height=436):
    path.write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 {height}" width="1120" height="{height}" role="img" aria-labelledby="title description">
<title id="title">{escape(title)}</title>
<desc id="description">{escape(description)}</desc>
<defs><linearGradient id="ink" x2="1" y2=".6"><stop stop-color="#0b2221"/><stop offset="1" stop-color="#113632"/></linearGradient></defs>
<rect width="1120" height="{height}" rx="20" fill="url(#ink)"/>
<g font-family="Arial, Helvetica, sans-serif" style="font-variant-numeric:tabular-nums">
{label(48, 64, title, 42, PAPER, 700, "start")}
{label(48, 109, description, 27, MUTED, 400, "start")}
{line(48, 138, 1072, 138)}
{"".join(chart)}
</g></svg>
""")


def generate_charts(methods):
    out = Path("docs/brand")
    responses = {m["id"]: [v["response"]["result"] for v in m["scenarios"]] for m in methods}
    lipids = responses["lipid-panel"]
    values = [v["ldl_mg_dl"] for v in lipids if v["equation"]]
    diff = values[-1] - values[0]
    marks = [line(48, 294, 1072, 294), line(152, 294, 968, 294, MINT, 4)]
    for i in range(-2, 31):
        x = round(152 + 816 * i * 0.5 / diff, 2)
        marks.append(line(x, 285, x, 303, RULE if x > 968 or x < 152 else MUTED))
    for value, name, accent in zip(
        values, ["Friedewald", "Sampson–NIH", "Martin–Hopkins"], [MINT, LIME, MINT], strict=True
    ):
        x = round(152 + 816 * (value - values[0]) / diff, 2)
        marks.extend(
            [
                label(x, 197, name, 27, MUTED, 600),
                label(x, 258, f"{value:.2f}", 56, PAPER, 700),
                f'<circle cx="{x}" cy="294" r="15" stroke="#0f2a28" stroke-width="6" fill="{accent}"/>',
            ]
        )
    marks.extend(
        [
            f'<path d="M152 329v35h202M968 329v35H766" fill="none" stroke="{MUTED}" stroke-width="2"/>',
            label(560, 376, f"{diff:.2f} mg/dL difference", 34, MINT, 700),
        ]
    )
    save(
        out / "example-ldl.svg",
        "One lipid panel, three LDL estimates",
        "Fasting sample in mg/dL   ·   Total cholesterol 250   /   HDL 40   /   Triglycerides 300",
        marks,
    )

    meals = responses["meal-nutrients"]
    marks = [
        label(48, 218, "Second label", 28, MUTED, 500, "start"),
        line(48, 265, 1072, 265),
        label(48, 349, "Total fiber", 29, MUTED, 600, "start"),
    ]
    for x, name, r in zip((414, 704, 970), ("Blank", "0 g", "2 g"), meals, strict=True):
        fiber = r["amounts"]["fiber_g"]
        color = LIME if fiber is None else MINT
        marks.extend(
            [
                label(x, 222, name, 42, PAPER, 700),
                f'<circle cx="{x}" cy="265" r="8" fill="{color}"/>',
                label(x, 353, "Unknown" if fiber is None else f"{fiber:g} g", 47, color, 700),
            ]
        )
    save(
        out / "example-meal.svg",
        "Does a blank field mean zero?",
        "The first item supplies 6 g of fiber. Only the second label changes.",
        marks,
    )

    from examples.cases import CASES

    starts = [datetime.fromisoformat(x["start"]) for x in CASES["sleep-variability"][0]["episodes"]]
    times = [x.hour * 60 + x.minute for x in starts]
    circular = responses["sleep-variability"][0]["onset_sd_hours"] * 60
    marks = [
        '<path d="M50 351Q258 131 466 351" fill="none" stroke="#4d7871" stroke-width="4"/>',
        '<path d="M163 264Q258 219 353 264" fill="none" stroke="#8be2c8" stroke-width="7"/>',
        line(258, 212, 258, 254, MUTED, 3),
        label(258, 335, "Midnight", 29, MUTED),
        line(514, 177, 514, 391),
        label(561, 203, "Standard deviation", 28, MUTED, 600, "start"),
    ]
    for time, x in zip(starts, (163, 353), strict=True):
        marks.extend(
            [
                label(x, 223, time.strftime("%H:%M"), 38, PAPER, 700),
                f'<circle cx="{x}" cy="264" r="15" fill="{LIME}" stroke="#0f2a28" stroke-width="5"/>',
            ]
        )
    for y, desc, value, color in [
        (281, "Linear", f"{pstdev(times):g} min", PAPER),
        (364, "Circular", f"≈ {circular:.0f} min", MINT),
    ]:
        marks.extend(
            [label(561, y, desc, 33, color, 500, "start"), label(1070, y, value, 46, color, 700, "end")]
        )
    save(
        out / "example-sleep.svg",
        "Two bedtimes, 20 minutes apart",
        "Two nights in Tallinn   ·   The same clock times give two measures of variability.",
        marks,
    )

    # Question Q15 and the GPT-6.2 Sol answers recorded in benchmarks/calculations/trials.jsonl.
    question = "A 7-year-old ate 218 g fruit and vegetables, excluding juice and starchy roots. Under WHO 2023 recommendations how many more grams reach the daily minimum?"
    alone, produce = 182, 218
    from biomathkit import calculate

    result = calculate("fruit-vegetable-intake", age_years=7, produce_g=produce)["result"]
    asked = wrap(question, 35)
    top = 238 + 27 * len(asked) + 48
    marks = []
    for x, name, tool, answer, color, verdict, sign in [
        (
            48,
            "AI alone",
            "No calculator available",
            alone,
            CORAL,
            f"{produce} + {alone} = {produce + alone} g, the minimum from age 10",
            "M-6-6 6 6M6-6-6 6",
        ),
        (
            572,
            "AI with BioMathKit",
            "BioMathKit · fruit-vegetable-intake",
            f"{result['gap_g']:g}",
            MINT,
            f"{result['minimum_g']:g} g is the WHO minimum for ages 6–9",
            "M-7 0-2 5 7-6",
        ),
    ]:
        marks.extend(
            [
                f'<rect x="{x}" y="162" width="500" height="{top + 196 - 162}" rx="18" fill="#0a1f1e" stroke="{RULE}" stroke-width="2"/>',
                label(x + 24, 200, name, 25, PAPER, 700, "start"),
                line(x, 218, x + 500, 218),
                f'<rect x="{x + 76}" y="238" width="400" height="{top - 258}" rx="18" fill="#1c4a44"/>',
                *[
                    label(x + 98, 272 + 27 * i, text, 20, PAPER, 400, "start")
                    for i, text in enumerate(asked)
                ],
                f'<rect x="{x + 24}" y="{top}" width="452" height="44" rx="10" fill="none" stroke="{RULE}" stroke-width="2" stroke-dasharray="6 5"/>',
                label(x + 40, top + 29, tool, 18, MUTED, 600, "start"),
                f'<circle cx="{x + 46}" cy="{top + 93}" r="22" fill="{RULE}"/>',
                label(x + 46, top + 99, "AI", 17, PAPER, 700),
                f'<rect x="{x + 82}" y="{top + 62}" width="170" height="62" rx="18" fill="#123431"/>',
                label(x + 104, top + 106, f"{answer} g", 38, color, 700, "start"),
                f'<circle cx="{x + 40}" cy="{top + 160}" r="15" fill="{color}"/>',
                f'<path d="{sign}" transform="translate({x + 40} {top + 160})" fill="none" stroke="#0b2221" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>',
                label(x + 66, top + 167, verdict, 19, color, 600, "start"),
            ]
        )
    save(
        out / "example-chat.svg",
        "Same question, two answers",
        "One recorded benchmark question   ·   Two separate GPT-6.2 Sol chats",
        marks,
        top + 224,
    )
