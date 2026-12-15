"""MedCalc-Bench Verified 1.0.8 comparison rules, without evaluating model text."""

import math
import re
from datetime import datetime

INTEGER = {4, 15, 16, 17, 18, 20, 21, 25, 27, 28, 29, 32, 33, 36, 43, 45, 48, 51, 69}


def pair(x):
    m = re.search(r"""\(?["']?(\d+)\s*(weeks?)?["']?,?\s*["']?(\d+)\s*(days?)?["']?\s*\)?""", x)
    return [int(m[1]), int(m[3])] if m else None


def extract(text, k):
    found = re.findall(r'[Aa]nswer":\s*(.*?)\}', text)
    if not found:
        return None
    x = found[-1].strip().strip('"')
    if k in (13, 68):
        m = re.match(r"(0?[1-9]|1[0-2])/(0?[1-9]|[12][0-9]|3[01])/(\d{4})", x)
        if m:
            try:
                return datetime.strptime(m[0], "%m/%d/%Y").strftime("%m/%d/%Y")
            except ValueError:
                return None
        return None
    if k == 69:
        return pair(x.replace("[", "(").replace("]", ")").replace("'", "").replace('"', ""))
    if k in INTEGER:
        m = re.search(r"(\d+) out of", x)
        if m:
            return int(m[1])
        m = re.search(r"-?\d+(, ?-?\d+)+", x)
        if m:
            return len(m[0].split(","))
    else:
        if re.search(r"str\((.*)\)", x):
            return None
        m = re.search(r"(-?\d+(\.\d+)?)\s*mL/min/1.73", x)
        if m:
            return float(m[1])
        matches = re.findall(r"(-?\d+(\.\d+)?)%", x)
        if matches:
            return float(matches[-1][0]) / 100
    nums = re.findall(r"-?\d+(?:\.\d+)?", x)
    if not nums:
        return None
    value = float(nums[-1])
    return value if math.isfinite(value) else None


def hit(r, v):
    if v is None:
        return False
    k = int(r["Calculator ID"])
    ref = r["Ground Truth Answer"]
    if k == 69:
        return v == pair(ref)
    if k in (13, 68):
        return datetime.strptime(ref, "%m/%d/%Y").strftime("%m/%d/%Y") == v
    if k in INTEGER:
        return round(v) == float(ref)
    return float(r["Lower Limit"]) <= v <= float(r["Upper Limit"])
