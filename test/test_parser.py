from decimal import Decimal

from src.parser import parse_nav


def test_na_nav():

    assert parse_nav("N.A.") is None


def test_empty_nav():

    assert parse_nav("") is None


def test_valid_nav():

    assert parse_nav("779.3871") == Decimal("779.3871")