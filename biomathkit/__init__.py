from importlib.metadata import version

from .calculators import (  # noqa: F401
    anthropometry,
    assessment,
    cardiovascular,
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
