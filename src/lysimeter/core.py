"""Core water-balance and evapotranspiration calculations for lysimeters.

All water-flux quantities are expressed as water-equivalent depths in
millimetres (mm) unless otherwise stated. The sign convention follows the
soil-water balance equation:

    ET = P + I - D - dS

where
    ET = evapotranspiration (water leaving the column, mm)
    P  = precipitation (mm)
    I  = irrigation (mm)
    D  = drainage out of the bottom of the column (mm)
    dS = change in stored water (mm), positive when storage increases
"""

from __future__ import annotations

from dataclasses import dataclass

# Density of liquid water at typical field temperatures (kg / m^3).
WATER_DENSITY_KG_PER_M3 = 1000.0


def mass_change_to_depth(mass_change_kg: float, area_m2: float) -> float:
    """Convert a measured mass change to an equivalent water depth.

    A weighing lysimeter records the mass of the soil column. A loss of water
    (e.g. through evapotranspiration) shows up as a decrease in mass. This
    converts a mass change in kilograms to a water-equivalent depth in mm.

    Args:
        mass_change_kg: Change in column mass, in kilograms. Negative values
            represent water leaving the column.
        area_m2: Surface area of the lysimeter, in square metres.

    Returns:
        Equivalent water depth in millimetres, carrying the sign of
        ``mass_change_kg``.

    Raises:
        ValueError: If ``area_m2`` is not strictly positive.
    """
    if area_m2 <= 0:
        raise ValueError("area_m2 must be positive")

    # volume (m^3) = mass (kg) / density (kg/m^3)
    # depth (m)    = volume (m^3) / area (m^2)
    # depth (mm)   = depth (m) * 1000
    volume_m3 = mass_change_kg / WATER_DENSITY_KG_PER_M3
    depth_m = volume_m3 / area_m2
    return depth_m * 1000.0


def evapotranspiration(
    precipitation: float,
    irrigation: float,
    drainage: float,
    delta_storage: float,
) -> float:
    """Compute evapotranspiration from the lysimeter water balance.

    Implements ``ET = P + I - D - dS``.

    Args:
        precipitation: Precipitation input, mm (>= 0).
        irrigation: Irrigation input, mm (>= 0).
        drainage: Drainage leaving the column, mm (>= 0).
        delta_storage: Change in stored water, mm (may be negative).

    Returns:
        Evapotranspiration in mm. May be negative in the presence of
        measurement noise or condensation/dew.

    Raises:
        ValueError: If any flux that must be non-negative is negative.
    """
    if precipitation < 0:
        raise ValueError("precipitation must be non-negative")
    if irrigation < 0:
        raise ValueError("irrigation must be non-negative")
    if drainage < 0:
        raise ValueError("drainage must be non-negative")

    return precipitation + irrigation - drainage - delta_storage


def water_balance_residual(
    precipitation: float,
    irrigation: float,
    drainage: float,
    delta_storage: float,
    evapotranspiration_mm: float,
) -> float:
    """Return the closure error of the water balance.

    A perfectly closed balance satisfies ``P + I - D - dS - ET == 0``. The
    residual quantifies how far a set of independently measured terms is from
    closing, which is useful for quality control.

    Returns:
        The residual in mm. Zero indicates perfect closure.
    """
    return (
        precipitation
        + irrigation
        - drainage
        - delta_storage
        - evapotranspiration_mm
    )


@dataclass(frozen=True)
class WaterBalance:
    """A single lysimeter water-balance accounting period.

    Attributes:
        precipitation: Precipitation input, mm.
        irrigation: Irrigation input, mm.
        drainage: Drainage out of the column, mm.
        delta_storage: Change in stored water over the period, mm.
    """

    precipitation: float
    irrigation: float
    drainage: float
    delta_storage: float

    @property
    def evapotranspiration(self) -> float:
        """Evapotranspiration for the period, mm."""
        return evapotranspiration(
            self.precipitation,
            self.irrigation,
            self.drainage,
            self.delta_storage,
        )

    @property
    def total_input(self) -> float:
        """Total water entering the column (P + I), mm."""
        return self.precipitation + self.irrigation

    def residual(self, measured_et: float) -> float:
        """Closure error against an independently measured ET, mm."""
        return water_balance_residual(
            self.precipitation,
            self.irrigation,
            self.drainage,
            self.delta_storage,
            measured_et,
        )
