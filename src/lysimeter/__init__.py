"""lysimeter: water-balance and evapotranspiration calculations.

A lysimeter measures the soil water balance. This package provides the core
calculations used to turn raw lysimeter measurements into water-balance terms
such as evapotranspiration (ET).
"""

from .core import (
    WaterBalance,
    evapotranspiration,
    mass_change_to_depth,
    water_balance_residual,
)

__all__ = [
    "WaterBalance",
    "evapotranspiration",
    "mass_change_to_depth",
    "water_balance_residual",
]

__version__ = "0.1.0"
