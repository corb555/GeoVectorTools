"""Tests for generic spatial extent filtering."""

import pandas as pd

from GeoVectorTools.spatial_matcher.extents import USWEST
from GeoVectorTools.spatial_matcher.spatial import filter_points_to_extent


def test_filter_points_to_uswest() -> None:
    frame = pd.DataFrame({
        "lon": [-118.2921377, -74.0060], "lat": [36.5785905, 40.7128],
    })

    result = filter_points_to_extent(frame, longitude="lon", latitude="lat", extent=USWEST, )

    assert len(result) == 1
    assert result.iloc[0]["lon"] == -118.2921377
    assert {"match_x", "match_y"} <= set(result.columns)
