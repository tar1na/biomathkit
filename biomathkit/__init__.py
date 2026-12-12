from importlib.metadata import version

from .calculators import (  # noqa: F401
    anthropometry,
    cardiovascular,
    conversion,
    energy,
    growth,
    longevity,
    metabolism,
    nutrition,
)
from .core import DatasetUnavailable
from .registry import REGISTRY, calculate

__version__ = version("biomathkit")
__all__ = ["DatasetUnavailable", "REGISTRY", "calculate", "__version__"]
