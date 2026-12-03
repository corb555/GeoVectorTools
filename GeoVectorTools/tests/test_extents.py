"""Tests for named extent handling."""

import pytest

from GeoVectorTools.spatial_matcher.extents import get_extent


def test_get_extent_is_case_insensitive() -> None:
    extent = get_extent("uswest")
    assert extent.name == "USWEST"
    assert extent.min_x == -14_137_600


def test_unknown_extent_raises() -> None:
    with pytest.raises(ValueError, match="Unknown extent"):
        get_extent("MARS")
