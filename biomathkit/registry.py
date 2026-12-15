"""One definition supplies the numerical function and every transport's schemas."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from functools import partial
from inspect import signature
from typing import Any

from pydantic import create_model

from .core import USED_TABLES, Contract, Data, method_files
from .references import SOURCES

# Discovery bands overlap where individual published protocols do.
POPULATIONS: dict[str, tuple[float, float]] = {
    "infant": (0, 1),
    "child": (1, 10),
    "adolescent": (10, 18),
    "pediatric": (0, 18),
    "adult": (18, 125),
    "older_adult": (65, 125),
}


class Evidence(Contract):
    type: str
    references: list[str]
    datasets: dict[str, str]


class Quality(Contract):
    complete: bool
    missing_inputs: list[str]
    estimated_inputs: list[str]


KINDS = {
    **dict.fromkeys(
        (
            "height-for-age",
            "weight-for-age",
            "head-circumference-for-age",
            "weight-for-length-height",
            "bmi-for-age",
            "dietary-reference",
        ),
        "reference_lookup",
    ),
    **dict.fromkeys(
        ("blood-pressure", "waist-ratios", "free-sugars", "metabolic-criteria"), "guideline_comparison"
    ),
    **dict.fromkeys(("ada-risk", "findrisc", "frailty-index"), "published_score"),
    **dict.fromkeys(
        (
            "concentration",
            "salt-sodium",
            "macronutrients",
            "meal-energy",
            "lipid-ratios",
            "ankle-brachial-index",
        ),
        "arithmetic",
    ),
    "heart-rate-variability": "descriptive_statistic",
}


@dataclass(frozen=True)
class Method:
    slug: str
    method: str
    category: str
    population: str
    lower: float
    upper: float
    references: list[str]
    formula: str
    limitation: str
    request: type[Contract]
    response: type[Contract]
    fn: Callable[..., Data]
    evidence_type: str
    version: str = "1.0.0"
    specialist: bool = False
    aliases: tuple[str, ...] = ()
    units: dict[str, str] | None = None

    @property
    def datasets(self) -> list[str]:
        return method_files(self.slug)

    def supports(self, population: str | None) -> bool:
        if population is None:
            return True
        lo, hi = POPULATIONS.get(population, (0, 0))
        return self.lower < hi and self.upper > lo

    def info(self) -> Data:
        return dict(
            id=self.slug,
            specialist=self.specialist,
            aliases=list(self.aliases),
            reference_files=self.datasets,
            result_units=self.units or {},
            primary_reference=self.references[0],
            evidence_type=self.evidence_type,
            method=self.method,
            category=self.category,
            population=self.population,
            populations=[p for p in POPULATIONS if self.supports(p)],
            min_years=self.lower,
            max_years_exclusive=self.upper,
            method_version=self.version,
            formula=self.formula,
            limitations=self.limitation,
            references=self.references,
        )

    def evaluate(self, request: Contract) -> Data:
        return self.evaluate_model(request).model_dump(mode="json")

    def evaluate_model(self, request: Contract) -> Contract:
        datasets: dict[str, str] = {}
        token = USED_TABLES.set(datasets)
        try:
            result = self.fn(request)
        except ArithmeticError as exc:
            raise ValueError("Invalid mathematical domain") from exc
        finally:
            USED_TABLES.reset(token)
        missing = sorted(set(result.pop("_missing", [])))
        estimated = sorted(set(result.pop("_estimated", [])))
        # Only messages produced for this invocation belong in the response.
        # The full method limitations remain available through info() and discovery.
        warnings = result.pop("_warnings", [])
        notes = result.pop("_notes", [])
        if missing and not warnings:
            warnings = ["Some inputs are missing. Check quality.missing_inputs before using the result."]
        return self.response.model_validate(
            dict(
                calculator=self.slug,
                method=self.method,
                method_version=self.version,
                evidence=dict(type=self.evidence_type, references=self.references, datasets=datasets),
                quality=dict(complete=not missing, missing_inputs=missing, estimated_inputs=estimated),
                result=result,
                warnings=list(dict.fromkeys(warnings)),
                notes=list(dict.fromkeys(notes)),
            )
        )


REGISTRY: dict[str, Method] = {}
_SPECIALIST: dict[str, Method] = {}


def catalog(*, include_specialist: bool = False) -> dict[str, Method]:
    """Bind the allowed methods to this instance, including nested verification."""
    methods = REGISTRY.copy()
    if include_specialist is True:
        methods.update(_SPECIALIST)
        verifier = methods["verify-answer"]
        methods[verifier.slug] = replace(verifier, fn=partial(verifier.fn, include_specialist=True))
    return methods


def register(
    slug: str,
    method: str,
    refs: str,
    formula: str,
    limitation: str,
    *,
    ages: tuple[float, float] = (18, 125),
    version: str = "1.0.0",
    kind: str | None = None,
    specialist: bool = False,
    aliases: tuple[str, ...] = (),
    units: dict[str, str] | None = None,
    **outputs: Any,
) -> Callable[[Callable[..., Data]], Callable[..., Data]]:
    def bind(fn: Callable[..., Data]) -> Callable[..., Data]:
        request = next(iter(signature(fn).parameters.values())).annotation
        if slug in REGISTRY or slug in _SPECIALIST or not set(refs.split()) <= SOURCES.keys():
            raise RuntimeError(slug)
        ident = slug.title().replace("-", "")
        fields: dict[str, Any] = {k: (v, ...) for k, v in outputs.items()}
        result = create_model(ident + "Result", __base__=Contract, **fields)
        wrapper: dict[str, Any] = {
            k: (v, ...)
            for k, v in dict(
                calculator=str,
                method=str,
                method_version=str,
                result=result,
                warnings=list[str],
                notes=list[str],
                evidence=Evidence,
                quality=Quality,
            ).items()
        }
        response = create_model(ident + "Response", __base__=Contract, **wrapper)
        population = "adult" if ages[0] >= 18 else "pediatric" if ages[1] <= 20 else "all"
        destination = _SPECIALIST if specialist else REGISTRY
        destination[slug] = Method(
            slug,
            method,
            fn.__module__.split(".")[-1],
            population,
            *ages,
            refs.split(),
            formula,
            limitation,
            request,
            response,
            fn,
            evidence_type=kind or KINDS.get(slug, "published_equation"),
            version=version,
            specialist=specialist,
            aliases=aliases,
            units=units,
        )
        return fn

    return bind


def dispatch(methods: dict[str, Method], calculator: str, inputs: Data) -> Data:
    if calculator not in methods:
        raise ValueError("Unknown calculator")
    spec = methods[calculator]
    return spec.evaluate(spec.request.model_validate(inputs))


def calculate(calculator: str, /, *, include_specialist: bool = False, **inputs: Any) -> Data:
    return dispatch(catalog(include_specialist=include_specialist), calculator, inputs)
