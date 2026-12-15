"""Small, case-sensitive catalog. Each row describes one measurand, not a unit family."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Final, Literal

from .calculators.conversion import FACTORS
from .core import Contract


class LabRule(Contract):
    conventional: str
    si: str
    factor: float
    offset: float = 0
    direction: Literal["conventional_to_si", "si_to_conventional"] = "conventional_to_si"
    source: str
    note: str = ""
    specimen: str = "serum"


LABS: Final[dict[str, LabRule]] = {}


def _add(
    names: str,
    conventional: str,
    si: str,
    factor: float,
    source: str = "ucum",
    note: str = "",
    specimen: str = "serum",
    *,
    ngsp: bool = False,
) -> None:
    for name in names.split():
        LABS[name] = LabRule(
            conventional=conventional,
            si=si,
            factor=factor,
            offset=2.152 if ngsp else 0,
            direction="si_to_conventional" if ngsp else "conventional_to_si",
            source=source,
            note=note,
            specimen=specimen,
        )


_add("glucose", "mg/dL", "mmol/L", FACTORS["glucose"], "cdc-chemistry")
_add(
    "cholesterol total_cholesterol hdl_cholesterol ldl_cholesterol non_hdl_cholesterol",
    "mg/dL",
    "mmol/L",
    FACTORS["cholesterol"],
    "cdc-lipids",
)
_add("triglycerides", "mg/dL", "mmol/L", FACTORS["triglycerides"], "cdc-lipids")
_add("creatinine", "mg/dL", "µmol/L", 88.4, "cdc-chemistry")
_add("urine_creatinine", "mg/dL", "mmol/L", 0.0884, "mayo-si", specimen="urine")
_add("urine_albumin", "mg/dL", "mg/L", 10, specimen="urine")
_add("bun", "mg/dL", "mmol/L", 0.357, "cdc-chemistry", "Mass of urea nitrogen to amount of urea.")
_add("urea", "mg/dL", "mmol/L", 10 / 60.0553, "nist-urea", "Mass of whole urea, not BUN.")
_add("uric_acid", "mg/dL", "µmol/L", 59.48, "cdc-chemistry")
_add("total_bilirubin", "mg/dL", "µmol/L", 17.1, "cdc-chemistry")
_add("albumin total_protein globulin", "g/dL", "g/L", 10, "cdc-chemistry")
_add("calcium", "mg/dL", "mmol/L", 0.25, "cdc-chemistry", "Total calcium.")
_add("magnesium", "mg/dL", "mmol/L", 0.4114, "quest-si")
_add("phosphorus", "mg/dL", "mmol/L", 0.323, "cdc-chemistry", "Mass expressed as phosphorus.")
_add("iron tibc uibc", "µg/dL", "µmol/L", 0.1791, "cdc-iron")
_add("ferritin", "ng/mL", "µg/L", 1)
_add("vitamin_d_25oh", "ng/mL", "nmol/L", 2.5, "ods-vitd", "Total 25-hydroxyvitamin D.")
_add("vitamin_b12", "pg/mL", "pmol/L", 0.738, "cdc-b")
_add("folate", "ng/mL", "nmol/L", 2.266, "cdc-b", "Serum folate expressed as folic acid equivalents.")
_add("crp hs_crp", "mg/dL", "mg/L", 10)
_add("hemoglobin", "g/dL", "g/L", 10, specimen="blood")
_add("hematocrit", "%", "L/L", 0.01, specimen="blood")
_add("wbc platelets neutrophils lymphocytes", "cells/µL", "10^9/L", 0.001, specimen="blood")
_add("rbc", "cells/µL", "10^12/L", 0.000001, specimen="blood")
_add("testosterone", "ng/dL", "nmol/L", 0.0347, "mayo-si", "Total testosterone.")
_add("estradiol", "pg/mL", "pmol/L", 3.671, "mayo-si")
_add("cortisol", "µg/dL", "nmol/L", 27.6, "mayo-si")
_add("free_t4", "ng/dL", "pmol/L", 12.87, "mayo-si")
_add("free_t3", "pg/mL", "pmol/L", 1.54, "mayo-si")
_add("tsh insulin", "µIU/mL", "mIU/L", 1)
_add("apob apoa1", "mg/dL", "g/L", 0.01)
_add("alt ast alkaline_phosphatase enzyme_activity", "U/L", "µkat/L", 1 / 60)
_add(
    "hba1c",
    "%",
    "mmol/mol",
    0.09148,
    "ngsp-ifcc",
    "NGSP percent = IFCC mmol/mol × 0.09148 + 2.152.",
    "blood",
    ngsp=True,
)
_add("lymphocytes_percent rdw_cv", "%", "%", 1, specimen="blood")
_add("mcv", "fL", "fL", 1, specimen="blood")
_add("sodium potassium chloride bicarbonate", "mEq/L", "mmol/L", 1)
_add("cystatin_c", "mg/L", "mg/L", 1)

LAB_REFS = " ".join(sorted({r.source for r in LABS.values()} | {"eas-lpa", "fhir-lab"}))
ALIASES = {
    "meq/L": "mEq/L",
    "10*9/L": "10^9/L",
    "10*12/L": "10^12/L",
    "/µL": "cells/µL",
    "µ[iU]/mL": "µIU/mL",
    "m[iU]/L": "mIU/L",
    "10⁹/L": "10^9/L",
    "10¹²/L": "10^12/L",
}


def canonical(unit: str) -> str:
    u = unit.strip().replace("μ", "µ").replace("mcg", "µg")
    if u.startswith("u"):
        u = "µ" + u[1:]
    u = u.replace("/uL", "/µL")
    return ALIASES.get(u, u)


@dataclass(frozen=True)
class Scale:
    unit: str
    multiplier: Decimal
    offset: Decimal = Decimal(0)
    reverse: bool = False

    def apply(self, value: float) -> float:
        x = Decimal(str(value))
        return float(
            (x - self.offset) / self.multiplier if self.reverse else x * self.multiplier + self.offset
        )


def scale(name: str, unit: str, target: str) -> Scale | str:
    rule = LABS.get(name)
    if not rule:
        return (
            "assay_dependent"
            if name in {"lpa", "lp(a)", "lipoprotein_a", "lipoprotein(a)"}
            else "unknown_analyte"
        )
    src = canonical(unit)
    dest = {"si": rule.si, "conventional": rule.conventional}.get(target, canonical(target))
    if {src, dest} - {rule.si, rule.conventional}:
        return "incompatible_unit"
    if src == dest:
        return Scale(dest, Decimal(1))
    forward_source = rule.si if rule.direction == "si_to_conventional" else rule.conventional
    return Scale(dest, Decimal(str(rule.factor)), Decimal(str(rule.offset)), src != forward_source)
