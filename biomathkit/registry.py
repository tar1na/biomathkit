"""One definition supplies the numerical function and every transport's schemas."""

from collections.abc import Callable
from dataclasses import dataclass
from inspect import signature
from typing import Any

from pydantic import create_model

from .core import Contract, Data
from .references import SOURCES

# Discovery bands overlap where individual published protocols do.
POPULATIONS = {
    "infant": (0, 1),
    "child": (1, 10),
    "adolescent": (10, 18),
    "pediatric": (0, 18),
    "adult": (18, 125),
    "older_adult": (65, 125),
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
    version: str = "1.0.0"

    def supports(self, population: str | None) -> bool:
        if population is None:
            return True
        lo, hi = POPULATIONS.get(population, (0, 0))
        return self.lower < hi and self.upper > lo

    def info(self) -> Data:
        return dict(
            id=self.slug,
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
        try:
            result = self.fn(request)
        except ArithmeticError as exc:
            raise ValueError("Invalid mathematical domain") from exc
        return self.response.model_validate(
            dict(
                calculator=self.slug,
                method=self.method,
                method_version=self.version,
                references=self.references,
                result=result,
                warnings=[self.limitation] if self.limitation else [],
            )
        ).model_dump(mode="json")


REGISTRY: dict[str, Method] = {}


def register(
    slug: str,
    method: str,
    refs: str,
    formula: str,
    limitation: str,
    *,
    ages: tuple[float, float] = (18, 125),
    version: str = "1.0.0",
    **outputs: Any,
) -> Callable[[Callable[..., Data]], Callable[..., Data]]:
    def bind(fn: Callable[..., Data]) -> Callable[..., Data]:
        request = next(iter(signature(fn).parameters.values())).annotation
        if slug in REGISTRY or not set(refs.split()) <= SOURCES.keys():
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
                references=list[str],
            ).items()
        }
        response = create_model(ident + "Response", __base__=Contract, **wrapper)
        population = "adult" if ages[0] >= 18 else "pediatric" if ages[1] <= 20 else "all"
        REGISTRY[slug] = Method(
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
            version=version,
        )
        return fn

    return bind


def calculate(calculator: str, /, **inputs: Any) -> Data:
    if calculator not in REGISTRY:
        raise ValueError("Unknown calculator")
    spec = REGISTRY[calculator]
    return spec.evaluate(spec.request.model_validate(inputs))
