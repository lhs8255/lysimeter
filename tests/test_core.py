"""Tests for lysimeter.core."""

import math

import pytest

from lysimeter.core import (
    WaterBalance,
    evapotranspiration,
    mass_change_to_depth,
    water_balance_residual,
)


class TestMassChangeToDepth:
    def test_one_kg_over_one_square_metre_is_one_mm(self):
        # 1 kg of water spread over 1 m^2 is exactly 1 mm deep.
        assert mass_change_to_depth(1.0, 1.0) == pytest.approx(1.0)

    def test_sign_is_preserved_for_water_loss(self):
        assert mass_change_to_depth(-2.0, 1.0) == pytest.approx(-2.0)

    def test_larger_area_gives_shallower_depth(self):
        assert mass_change_to_depth(1.0, 2.0) == pytest.approx(0.5)

    def test_zero_mass_change_is_zero_depth(self):
        assert mass_change_to_depth(0.0, 5.0) == 0.0

    def test_non_positive_area_raises(self):
        with pytest.raises(ValueError, match="area_m2 must be positive"):
            mass_change_to_depth(1.0, 0.0)
        with pytest.raises(ValueError):
            mass_change_to_depth(1.0, -1.0)


class TestEvapotranspiration:
    def test_basic_balance(self):
        # P=10, I=5, D=2, dS=1 -> ET = 10 + 5 - 2 - 1 = 12
        assert evapotranspiration(10.0, 5.0, 2.0, 1.0) == pytest.approx(12.0)

    def test_negative_storage_increases_et(self):
        # Storage dropped (dS negative) -> more water left as ET.
        assert evapotranspiration(0.0, 0.0, 0.0, -3.0) == pytest.approx(3.0)

    def test_can_be_negative_with_dew(self):
        # No inputs but storage grew -> apparent negative ET (e.g. dew).
        assert evapotranspiration(0.0, 0.0, 0.0, 2.0) == pytest.approx(-2.0)

    @pytest.mark.parametrize(
        "p, i, d",
        [(-1.0, 0.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, -1.0)],
    )
    def test_negative_required_fluxes_raise(self, p, i, d):
        with pytest.raises(ValueError):
            evapotranspiration(p, i, d, 0.0)


class TestWaterBalanceResidual:
    def test_perfect_closure_is_zero(self):
        et = evapotranspiration(10.0, 5.0, 2.0, 1.0)
        assert water_balance_residual(10.0, 5.0, 2.0, 1.0, et) == pytest.approx(0.0)

    def test_residual_reports_gap(self):
        # True ET is 12; measured 11 -> residual of +1 mm.
        assert water_balance_residual(10.0, 5.0, 2.0, 1.0, 11.0) == pytest.approx(1.0)


class TestWaterBalanceDataclass:
    def test_evapotranspiration_property(self):
        wb = WaterBalance(precipitation=10.0, irrigation=5.0, drainage=2.0, delta_storage=1.0)
        assert wb.evapotranspiration == pytest.approx(12.0)

    def test_total_input(self):
        wb = WaterBalance(8.0, 4.0, 0.0, 0.0)
        assert wb.total_input == pytest.approx(12.0)

    def test_residual_against_measured_et(self):
        wb = WaterBalance(10.0, 5.0, 2.0, 1.0)
        assert wb.residual(wb.evapotranspiration) == pytest.approx(0.0)
        assert wb.residual(10.0) == pytest.approx(2.0)

    def test_is_frozen(self):
        wb = WaterBalance(1.0, 2.0, 3.0, 4.0)
        with pytest.raises(Exception):
            wb.precipitation = 9.0  # type: ignore[misc]

    def test_consistency_with_functional_api(self):
        wb = WaterBalance(7.5, 2.5, 1.0, 0.5)
        assert math.isclose(
            wb.evapotranspiration,
            evapotranspiration(7.5, 2.5, 1.0, 0.5),
        )
