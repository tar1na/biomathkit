# Numerical overlap by test calculator ID. Does not imply all eligibility information is present.
METHODS = {
    3: ("egfr",),
    6: ("bmi",),
    10: ("reference-weight",),
    11: ("qtc",),
    19: ("fib-4",),
    30: ("serum-osmolality",),
    31: ("homa1",),
    39: ("anion-gap",),
    44: ("lipid-panel", "friedewald"),
    56: ("qtc",),
    57: ("qtc",),
    58: ("qtc",),
    60: ("body-surface-area",),
}

PREVENTIVE = {
    5: ("pressure-summary",),
    13: ("pregnancy-dates",),
    61: ("weight-at-bmi",),
    68: ("pregnancy-dates",),
    69: ("pregnancy-dates",),
}
# These are method families, not assertions about subject eligibility or conventions.
# IDs 63 and 66 use gap_excess, not delta_gap. ID 62 uses a different weight convention.
SPECIALIST = {
    4: ("cha2ds2-vasc",),
    25: ("has-bled",),
    26: ("hillier-sodium",),
    40: ("fena",),
    46: ("framingham-hard-chd",),
    59: ("qtc-rautaharju",),
    **{k: ("acid-base-gaps",) for k in range(63, 68)},
}
