"""Plain-function tests, the style the book writes for nose.
nose no longer works on current Python, so run these with:  pytest test_nose_style.py
"""
import pytest

from implementation import Counter, SoldOut


def test_book_one():
    assert Counter(2).book() == 1


def test_sold_out():
    with pytest.raises(SoldOut):
        Counter(0).book()
