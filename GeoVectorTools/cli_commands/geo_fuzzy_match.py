"""CLI adapter for geo_fuzzy_match."""
from __future__ import annotations

import argparse

from geo_framework.cli import Command


class GeoFuzzyMatch(Command):
    """A generic utility to link records between two geospatial datasets.

    This script solves the common challenge of joining two geospatial datasets that
    lack a shared, unique identifier. It identifies the best match for each record
    in an "auxiliary" dataset by evaluating its spatial proximity and name similarity
    against records in a "master" dataset.

    The matching algorithm is a multi-stage process that combines spatial and
    textual analysis to identify high-quality matches:

    1.  **Spatial Index Construction:** The script builds an in-memory R-tree spatial
        index from the coordinates of all records in the master file. This data
        structure enables computationally efficient geographic queries.

    2.  **Candidate Search (Spatial Filter):** For each auxiliary record, the script
        queries the spatial index to identify a small subset of candidate matches
        from the master file. This search is limited to records within a configured
        spatial radius (e.g., 150 meters), significantly reducing the number of
        name comparisons required.

    3.  **Text Normalization:** To ensure accurate comparisons, all names from both
        datasets are processed through a normalization pipeline. This involves
        Unicode normalization (to resolve accents and special characters like ‘ vs. ’),
        removal of punctuation, and the stripping of configurable 'noise words.'

    4.  **Configurable Text Scoring:** The script calculates a name similarity score
        using a configurable strategy. The recommended 'harmonic_partial' mode
        combines an overall similarity metric (`token_sort_ratio`) with a core
        substring match metric (`partial_ratio`) to produce a score that is robust
        to both minor typos and variations in naming specificity.

    5.  **Piecewise Quality Scoring:** The script translates both the raw name score
        and the raw distance (in meters) into normalized quality scores (0-100) using
        configurable, piecewise linear functions. This allows for the modeling of
        non-linear relationships, such as creating a "dead zone" where very close
        points receive a maximum score or a steep "falloff" for poor name matches.

    6.  **Final Combined Score & Match Decision:** A final, holistic match score is
        calculated by combining the name and distance quality scores using a
        harmonic mean. This method strongly penalizes imbalance, ensuring a
        candidate must score highly on BOTH proximity and name similarity to qualify.
        A candidate is considered a definitive match only if this final combined
        score is above a configured threshold.

    Usage:
      This utility is designed to be run as a command-line tool which can be integrated
      into a data pipeline. It consumes two CSV files and a YAML configuration file,
      and produces an enrichment CSV containing the matched data.

    Input File Requirements:
      - --master: A CSV file for the master dataset. Must contain at least the
        following columns as defined in the config: a unique ID,
        a name, 'lon', and 'lat'.
      - --auxiliary: A CSV file for the auxiliary dataset. Must contain at least
        a name, 'lon', and 'lat', as well as any data columns to be merged.

    Example Usage:
        python geo_fuzzy.py \
            --master /path/to/restaurants.csv \
            --auxiliary /path/to/health_ratings.csv \
            --config /path/to/match_config.yml \
            --output /path/to/matched_scores.csv"""

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """Register the operation-specific arguments."""
        from GeoVectorTools.geo_fuzzy_match import add_cli_arguments

        add_cli_arguments(parser)

    def execute(self) -> None:
        """Execute the operation and propagate its original failure status."""
        from GeoVectorTools.geo_fuzzy_match import execute_cli

        status = execute_cli(self.args)
        if status not in (None, 0):
            raise SystemExit(status)
