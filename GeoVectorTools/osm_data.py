import logging
from pathlib import Path
from typing import Iterator, Tuple, List

from GeoVectorTools.normalize_units import normalize_units
from GeoVectorTools.significant_tag_counter import SignificantTagCounter
from GeoVectorTools.text_substitution import TextSubstitutions
import osmium

MODE_FEATURE_VALUE = "value"
MODE_ASIS = "asis"
MODE_PRESENCE = "presence"
VALID_MODES = {MODE_FEATURE_VALUE, MODE_ASIS, "score", MODE_PRESENCE}
ALTERNATE_NAME = "name:en"

LOGGER = logging.getLogger(__name__)


class OSMData:
    """
    Extract configured source attributes from OSM elements into a base CSV.

    The ``features`` configuration determines which OSM tags are extracted.
    Source values may be normalized and significant tags counted. This class
    does not discover, validate, or merge downstream enrichment CSVs.
    """

    def __init__(self, configuration, file_paths: dict, debug_nodes: List[str], alternate_name=None):
        """
        Initializes OSMData.

        Args:
            configuration (dict): Parsed YAML configuration.
            file_paths (dict): Dictionary of file paths used in the pipeline.
            debug_nodes (List[str]): List of node IDs for verbose output.
        """
        self.core_columns = ["osm_id", "name", "lat", "lon", "osm_category", "category"]
        self.debug_nodes = debug_nodes
        self.helper_log_level = 1 if LOGGER.isEnabledFor(logging.DEBUG) else 0
        self.alternate_name = ALTERNATE_NAME if alternate_name is None else alternate_name

        self.require_name = configuration.get("require_name", True)
        if self.require_name:
            LOGGER.info(f"Features without a 'name'  or '{self.alternate_name}' tag will be dropped")

        self.text_replace = TextSubstitutions(file_paths["substitution"], self.helper_log_level)
        self.tag_counter = SignificantTagCounter(file_paths["ignore_tags"], debug_nodes,
                                                 self.helper_log_level)

        LOGGER.debug("Convert distances to meters: %s",
                     "enabled" if self.text_replace.convert_units else "disabled")

        self.feature_config = configuration["features"]
        self._source_features = list(self._iter_feature_weights())
        self._observed_features: set[str] = set()

        self._feature_data = []
        self.counter = 0

    @property
    def feature_data(self):
        """Returns the in-memory list of extracted feature dictionaries."""
        return self._feature_data

    def extract_features(self, n: osmium.osm.Node, osm_category: str, sub_category) -> None:
        """
        Extracts feature values for an OSM node and appends results to internal list.
            The value of the feature is added if mode is MODE_FEATURE_VALUE.  The value
            may be normalized.
            Otherwise, the "presence" value is appended (e.g. 1.0 if item is present).

        Args:
            n (osmium.osm.Node): The OSM node object.
            osm_category (str): OSMCategory derived from matching tag in `output_tag`. (e.g.
            Natural)
            sub_category (str): SubCategory derived from matching tag in `output_tag`. (e.g. Peak)

        """
        # osm_id = str(n.id).strip()

        raw_osm_id = n.id
        name = n.tags.get("name") or n.tags.get(self.alternate_name)

        if isinstance(n, osmium.osm.Relation):
            # If the object is a relation, negate the ID to match osm2pgsql.
            osm_id = str(-raw_osm_id)
        else:
            # For nodes and ways, use the positive ID.
            osm_id = str(raw_osm_id)

        if self.require_name and not name:
            self.node_dbg(
                osm_id,
                f"Dropped because neither 'name' nor '{self.alternate_name}' is present."
            )
            return

        lat = n.lat if isinstance(n, osmium.osm.Node) else 0.0
        lon = n.lon if isinstance(n, osmium.osm.Node) else 0.0

        new_row = {
            "osm_id": osm_id, "name": name, "osm_category": osm_category,
            "category": sub_category, "lat": lat, "lon": lon,
        }

        feature_values = {}
        warned_features = getattr(self, "_warned_features", set())

        # Extract specified features
        for feature, weight, mode in self._source_features:
            if feature in self.core_columns:
                continue

            if feature == "tag_count":
                # Calculated feature - tag_count
                feature_values[feature] = self.tag_counter.count(n.tags, osm_id,
                                                                 self.helper_log_level)
                self._observed_features.add(feature)
                continue

            raw_value = n.tags.get(feature)
            if raw_value is None:
                # Do not invent an absent source field just because it is
                # mentioned by the downstream model's feature configuration.
                continue
            self._observed_features.add(feature)
            try:
                if mode == MODE_ASIS:
                    feature_values[feature] = raw_value
                elif mode == MODE_FEATURE_VALUE:
                    converted = self.text_replace.substitute(raw_value)
                    feature_values[feature] = (
                        normalize_units(converted)
                        if self.text_replace.convert_units else float(converted)
                    )
                else:
                    # Preserve existing presence semantics, including mode=score.
                    if feature not in warned_features:
                        try:
                            float(raw_value)
                            LOGGER.warning(
                                "Feature %r may be numeric (%r) but is configured as presence (1.0)",
                                feature, raw_value,
                            )
                            warned_features.add(feature)
                            self._warned_features = warned_features
                        except (ValueError, TypeError):
                            pass
                    feature_values[feature] = 1.0
            except Exception as e:
                LOGGER.warning("Failed to process tag %r: %s", feature, e)
                feature_values[feature] = "" if mode == MODE_ASIS else 0.0

        new_row.update(feature_values)
        self.node_dbg(osm_id, f"Extracted {new_row}")

        self._feature_data.append(new_row)

    def _iter_feature_weights(self) -> Iterator[Tuple[str, float, str]]:
        """
        Iterate the features config and yield (feature, weight, mode) triples.
        The weight field is optional. 0 will be returned if not present.

        YAML format:
            features:
              - wikipedia:
                  weight: 5
                  mode: "presence"
              - name:
                  mode: "presence"
              - prominence:
                  weight: 20
                  mode: "value"

        Returns:
            Iterator[Tuple[str, float, str]]: (feature, weight, mode)

        Raises:
            ValueError: If the feature definition is invalid or missing required keys.
        """
        for entry in self.feature_config:
            if isinstance(entry, dict) and len(entry) == 1:
                feature, config = next(iter(entry.items()))
                try:
                    mode = config["mode"]
                    if mode not in VALID_MODES:
                        raise ValueError(f"Invalid mode '{mode}' for feature '{feature}'. "
                                         f"Expected one of {sorted(VALID_MODES)}.")
                    weight = config.get("weight", 0.0)
                    yield feature, weight, mode
                except KeyError as e:
                    raise ValueError(f"Missing required key in feature config for '{feature}': {e}")
            else:
                raise ValueError(f"Invalid feature config entry: {entry}")

    def output_features(self, filepath: Path) -> None:
        """
        Writes source-derived feature rows to a CSV file.

        Args:
            filepath (Path): Output file path.
        """
        import csv
        # Emit only features actually observed in OSM, without placeholders.
        dynamic_columns = sorted(self._observed_features - set(self.core_columns))
        columns = self.core_columns + dynamic_columns

        LOGGER.info("Saving extract file: %s", filepath)
        LOGGER.debug("Rows: %d", len(self._feature_data))
        LOGGER.debug("Columns: %s", columns)

        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=columns, extrasaction='ignore')
            writer.writeheader()
            for row in self._feature_data:
                writer.writerow(row)

    def node_dbg(self, osm_id: str, msg: str):
        """Logs debug messages for selected nodes."""
        if self.debug_nodes and osm_id in self.debug_nodes:
            LOGGER.debug("%s: %s", osm_id, msg)
