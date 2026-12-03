"""Tests for generic source loading and conversions."""

from pathlib import Path

import pandas as pd
from GeoVectorTools.spatial_matcher.models import ColumnConversion, SourceSpec
from GeoVectorTools.spatial_matcher.sources import load_source


def test_generic_conversion_and_created_match_field(tmp_path: Path) -> None:
    source_path = tmp_path / "external.csv"
    pd.DataFrame({
        "latitude": [36.5], "longitude": [-118.2], "height_ft": [10_000], "prominence_ft": [2_000],
    }).to_csv(source_path, index=False)

    spec = SourceSpec(latitude="latitude", longitude="longitude", match_field="height_m",
        conversions=(ColumnConversion(source="height_ft", target="height_m", factor=0.3048, ),),
        retain_fields=("prominence_ft",), )

    frame = load_source(source_path, spec, "external")

    assert frame.loc[0, "height_m"] == 3048.0
