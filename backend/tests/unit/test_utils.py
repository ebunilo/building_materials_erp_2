"""Tests for money and quantity utility functions."""

from __future__ import annotations

from decimal import Decimal

from app.shared.utils import round_money, round_quantity


def test_round_money_half_up() -> None:
    assert round_money(Decimal("1.23456")) == Decimal("1.2346")


def test_round_money_truncates_correctly() -> None:
    assert round_money(Decimal("9.9999999")) == Decimal("10.0000")


def test_round_quantity_six_places() -> None:
    assert round_quantity(Decimal("1.1234567")) == Decimal("1.123457")


def test_round_money_no_float_contamination() -> None:
    # Confirm no floating-point contamination
    result = round_money(Decimal("0.1") + Decimal("0.2"))
    assert isinstance(result, Decimal)
    assert result == Decimal("0.3000")
