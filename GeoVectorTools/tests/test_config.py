"""Tests for YAML matching configuration."""

from pathlib import Path

from GeoVectorTools.spatial_matcher.config import load_matching_config

CONFIG_PATH = Path(__file__).parents[1] / "config" / "kirmse_peaks.yml"


def test_load_kirmse_configuration() -> None:
    config = load_matching_config(CONFIG_PATH)

    assert config.osm.id_column == "osm_id"
    assert config.osm.match_field == "ele"
    assert config.external.match_field == "elevation_m"
    assert len(config.external.conversions) == 2
    assert config.external.conversions[0].factor == 0.3048
