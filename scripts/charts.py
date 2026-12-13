"""Generate accessible example charts from the same fixtures as the HTTP guide."""

from datetime import datetime
from html import escape
from pathlib import Path
from statistics import pstdev

MINT = "#8be2c8"
LIME = "#dbf6a0"
PAPER = "#f4fbfa"
MUTED = "#b5d3cb"
RULE = "#39635d"


def label(x, y, content, size=28, color=PAPER, weight=500, anchor="middle"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}" font-weight="{weight}">{escape(str(content))}</text>'


def line(a, b, c, d, color=RULE, width=2):
    return f'<path d="M {a} {b} L {c} {d}" stroke="{color}" stroke-width="{width}"/>'


def save(path, title, description, chart):
    path.write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 436" width="1120" height="436" role="img" aria-labelledby="title description">
<title id="title">{escape(title)}</title>
<desc id="description">{escape(description)}</desc>
<defs><linearGradient id="ink" x2="1" y2=".6"><stop stop-color="#0b2221"/><stop offset="1" stop-color="#113632"/></linearGradient></defs>
<rect width="1120" height="436" rx="20" fill="url(#ink)"/>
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
