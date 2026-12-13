from importlib.metadata import version

from .calculators import (  # noqa: F401
    agents,
    anthropometry,
    assessment,
    cardiovascular,
    chemistry,
    conversion,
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
    renal,
    supplements,
    trends,
)
from .calculators.optimization import SolverUnavailable
from .core import DatasetUnavailable
from .quantities import NUTRIENTS
from .registry import REGISTRY, calculate

__version__ = version("biomathkit")
__all__ = [
    "NUTRIENTS",
    "SolverUnavailable",
    "DatasetUnavailable",
    "REGISTRY",
    "calculate",
    "__version__",
]
