from importlib.metadata import version

from .calculators import (  # noqa: F401
    agents,
    anthropometry,
    assessment,
    cardiovascular,
    chemistry,
    conversion,
    diaries,
    diet,
    energy,
    food,
    growth,
    laboratory,
    lifestyle,
    longevity,
    metabolism,
    nutrition,
    optimization,
    prevention,
    recovery,
    renal,
    specialist,
    supplements,
    trends,
)
from .calculators.optimization import SolverUnavailable
from .core import DatasetUnavailable
from .quantities import NUTRIENTS
from .registry import REGISTRY, calculate, catalog

__version__ = version("biomathkit")
__all__ = [
    "NUTRIENTS",
    "SolverUnavailable",
    "DatasetUnavailable",
    "REGISTRY",
    "calculate",
    "catalog",
    "__version__",
]
