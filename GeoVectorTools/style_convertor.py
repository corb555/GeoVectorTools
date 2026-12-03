"""Convert a development MapLibre style to use statically hosted resources.

Read a MapLibre GL style JSON file configured for local development with
Martin Tile Server and Maputnik, and write a derived style JSON file for
production deployment using static PMTiles and other hosted resources.

The conversion updates supported resource URLs:

* Vector sources: Replace HTTP tile endpoints with ``pmtiles://`` URLs.
* Raster sources: Replace HTTP tile endpoints with derived PMTiles URLs.
* Glyphs: Replace the root ``glyphs`` URL with the configured static font URL.
* Sprites: Replace the root ``sprite`` URL with the configured static sprite
  URL, convert local development URLs to relative paths, or preserve
  non-local external URLs.

Only explicitly supported source patterns are converted. Unsupported source
types and ambiguous URLs produce descriptive errors.

The input style is not modified.
"""
from __future__ import annotations

"""
TODO
This should read the style with a json reader
This should get parameters from args instead of YAML:

  vector_sources:
    omt: uswest.pmtiles
  glyphs_url: /fonts/{fontstack}/{range}.pbf

"""

import argparse
from collections.abc import Mapping
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import tempfile
from typing import Any
from urllib.parse import urlparse

import yaml

HTTP_URL_PATTERN = re.compile(r"^https?://", re.IGNORECASE)
TILE_COORD_PATTERN = re.compile(r"/\{z\}/\{x\}/\{y\}(?:\.[a-zA-Z0-9]+)?")
SAFE_SUFFIX_PATTERN = re.compile(r"^[-_.A-Za-z0-9]+$")
SAFE_PMTILES_FILENAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*\.pmtiles$")

STYLE_SECTION = "convert_style"
JSON_EXTENSION = ".json"
PMTILES_EXTENSION = ".pmtiles"
PMTILES_SCHEME = "pmtiles://"

VECTOR_TYPE = "vector"
RASTER_TYPE = "raster"
SUPPORTED_SOURCE_TYPES = {VECTOR_TYPE, RASTER_TYPE}

DEFAULT_GLYPHS_URL = "/fonts/{fontstack}/{range}.pbf"
DEFAULT_JSON_INDENT = 2
LOCAL_HOSTNAMES = {"localhost", "127.0.0.1", "::1"}

ALLOWED_CONFIG_KEYS = {"input_file", "output_suffix", "overwrite", "glyphs_url", "sprite_url",
    "vector_sources", }


class StyleConversionOrchestrator:
    """Coordinate validation, conversion, and output writing."""

    def __init__(
            self, path_builder: OutputPathBuilder,
            parameter_validator: ConversionParameterValidator, reader: StyleJsonReader,
            structure_validator: StyleStructureValidator, converter: StyleConverter,
            writer: AtomicStyleWriter, ) -> None:
        """Create an orchestrator from focused collaborators.

        Args:
            path_builder: Builds the derived output path.
            parameter_validator: Validates user parameters.
            reader: Reads the input style JSON.
            structure_validator: Validates source style structure.
            converter: Converts validated style content.
            writer: Writes output atomically.
        """
        self._path_builder = path_builder
        self._parameter_validator = parameter_validator
        self._reader = reader
        self._structure_validator = structure_validator
        self._converter = converter
        self._writer = writer

    def run(self, parameters: ConversionParameters) -> Path:
        """Run the full conversion workflow.

        Args:
            parameters: Conversion settings.

        Returns:
            Path to the written output file.

        Raises:
            StyleConversionError: If validation, conversion, or writing fails.
        """
        paths = self._build_paths(parameters)
        self._parameter_validator.validate(parameters, paths)

        source_style = self._reader.read(paths.input_file)
        self._structure_validator.validate(source_style, parameters.vector_source_map)

        converted_style = self._converter.convert(source_style, parameters)
        self._writer.write(converted_style, paths.output_file)

        return paths.output_file

    def _build_paths(self, parameters: ConversionParameters) -> ConversionPaths:
        """Build the conversion path bundle."""
        output_file = self._path_builder.build(parameters.input_file, parameters.output_suffix)
        return ConversionPaths(input_file=parameters.input_file, output_file=output_file)


class StyleConversionError(Exception):
    """Raised when style validation or conversion fails."""


@dataclass(frozen=True)
class ConversionParameters:
    """User-supplied conversion settings.

    Args:
        input_file: Source local-development MapLibre style JSON file.
        vector_source_map: Mapping of style source names to PMTiles filenames.
        output_suffix: Suffix appended to the input stem to derive the output
            filename. For example, ``styles`` + ``_S`` becomes
            ``styles_S.json``.
        overwrite: Whether an existing output file may be replaced.
        glyphs_url: Static glyph/font URL pattern for the converted style.
        sprite_base_url: Optional static sprite base URL. MapLibre expects this
            value without the ``.json`` or ``.png`` extension.
    """

    input_file: Path
    vector_source_map: dict[str, str]
    output_suffix: str
    overwrite: bool
    glyphs_url: str
    sprite_base_url: str | None


class StyleConverter:
    """Convert validated style content to the static PMTiles format."""

    def convert(
            self, style: dict[str, Any], parameters: ConversionParameters, ) -> dict[str, Any]:
        """Return a converted copy of a validated style.

        Args:
            style: Parsed and validated source style.
            parameters: Conversion parameters.

        Returns:
            Converted style dictionary.

        Raises:
            StyleConversionError: If an unexpected unsupported source appears.
        """
        converted_style = dict(style)

        converted_style["sources"] = self._convert_sources(style["sources"],
            parameters.vector_source_map, )
        converted_style["glyphs"] = parameters.glyphs_url

        if "sprite" in style:
            converted_style["sprite"] = self._convert_sprite(style["sprite"],
                parameters.sprite_base_url, )

        return converted_style

    def _convert_sources(
            self, sources: dict[str, Any], vector_source_map: dict[str, str], ) -> dict[str, Any]:
        """Convert every source object."""
        return {source_name: self._convert_source(source_name, source, vector_source_map) for
            source_name, source in sources.items()}

    def _convert_source(
            self, source_name: str, source: dict[str, Any], vector_source_map: dict[str, str],
    ) -> \
    dict[str, Any]:
        """Dispatch conversion by source type."""
        source_type = source["type"]

        if source_type == VECTOR_TYPE:
            return self._convert_vector_source(source_name, source, vector_source_map)

        if source_type == RASTER_TYPE:
            return self._convert_raster_source(source_name, source)

        raise StyleConversionError(f'Unsupported source type for "{source_name}": {source_type}')

    def _convert_vector_source(
            self, source_name: str, source: dict[str, Any], vector_source_map: dict[str, str],
    ) -> \
    dict[str, Any]:
        """Convert an HTTP vector tile source into a PMTiles URL source."""
        converted_source = dict(source)
        converted_source.pop("tiles", None)
        converted_source["url"] = f"{PMTILES_SCHEME}{vector_source_map[source_name]}"
        return converted_source

    def _convert_raster_source(self, source_name: str, source: dict[str, Any]) -> dict[str, Any]:
        """Convert a raster source to a derived PMTiles URL.

        The raster archive name is derived from the local development endpoint.
        This is intentionally strict so an unexpected URL does not silently
        create a wrong PMTiles reference.
        """
        converted_source = dict(source)
        source_url_or_tile = converted_source.pop("url", None)

        if source_url_or_tile is None:
            tiles = converted_source.pop("tiles")
            source_url_or_tile = tiles[0]

        raster_name = self._extract_raster_name(source_name, source_url_or_tile)
        converted_source["url"] = f"{PMTILES_SCHEME}{raster_name}{PMTILES_EXTENSION}"
        return converted_source

    def _extract_raster_name(self, source_name: str, source_url_or_tile: str) -> str:
        """Derive a PMTiles filename stem from a raster HTTP URL."""
        parsed_url = urlparse(source_url_or_tile)
        path_without_zxy = TILE_COORD_PATTERN.sub("", parsed_url.path)
        raster_name = path_without_zxy.strip("/")

        if not raster_name:
            raise StyleConversionError(
                f'Could not derive a PMTiles name for raster source "{source_name}" '
                f"from URL: {source_url_or_tile}")

        if "/" in raster_name or "\\" in raster_name:
            raise StyleConversionError(
                f'Raster source "{source_name}" maps to "{raster_name}", which is not '
                "a filename-safe PMTiles stem. Use a simpler local endpoint or add "
                "explicit raster-source mapping support.")

        return raster_name.removesuffix(PMTILES_EXTENSION)

    def _convert_sprite(self, original_sprite: str, sprite_base_url: str | None) -> str:
        """Convert or preserve the root sprite URL.

        If ``sprite_base_url`` is supplied, it wins. Otherwise, local development
        sprite URLs are converted to relative paths and non-local URLs are kept.
        Local sprite URLs with query strings or fragments are rejected because the
        MapLibre sprite value is a base URL and query handling can be renderer-
        dependent.
        """
        if sprite_base_url:
            return sprite_base_url

        parsed = urlparse(original_sprite)

        if parsed.hostname in LOCAL_HOSTNAMES:
            if not parsed.path:
                raise StyleConversionError(
                    f"Could not derive a relative sprite path from: {original_sprite}")

            if parsed.query or parsed.fragment:
                raise StyleConversionError(
                    "Local sprite URLs with query strings or fragments are not supported "
                    f"for automatic conversion: {original_sprite}. Set convert_style.sprite_url "
                    "explicitly in the YAML config.")

            return parsed.path

        return original_sprite


@dataclass(frozen=True)
class ConversionPaths:
    """Resolved style input and output paths.

    Args:
        input_file: Source style path.
        output_file: Derived output style path.
    """

    input_file: Path
    output_file: Path


class StyleJsonReader:
    """Read and parse a MapLibre style JSON file."""

    def read(self, input_file: Path) -> dict[str, Any]:
        """Load a style JSON file.

        Args:
            input_file: File to read.

        Returns:
            Parsed style object.

        Raises:
            StyleConversionError: If the file is missing, unreadable, invalid
                JSON, or does not contain a root object.
        """
        if input_file.is_dir():
            raise StyleConversionError(f"Input path is a directory, not a file: {input_file}")

        try:
            with input_file.open("r", encoding="utf-8") as file_obj:
                style = json.load(file_obj)
        except FileNotFoundError as exc:
            raise StyleConversionError(f"Input file does not exist: {input_file}") from exc
        except PermissionError as exc:
            raise StyleConversionError(f"Input file is not readable: {input_file}") from exc
        except json.JSONDecodeError as exc:
            raise StyleConversionError(
                f"Input file is not valid JSON: {input_file}. {exc}") from exc

        if not isinstance(style, dict):
            raise StyleConversionError("Input JSON root must be an object.")

        return style


class OutputPathBuilder:
    """Build and validate the derived output style path."""

    def build(self, input_file: Path, output_suffix: str) -> Path:
        """Create the output path from the input path and suffix.

        Args:
            input_file: Input style JSON path.
            output_suffix: Suffix to append to the input stem.

        Returns:
            Output path in the same directory as ``input_file``.

        Raises:
            StyleConversionError: If the input extension or output suffix is
                unsafe, or if the output would equal the input file.
        """
        self._validate_input_extension(input_file)
        self._validate_output_suffix(output_suffix)

        output_name = f"{input_file.stem}{output_suffix}{JSON_EXTENSION}"
        output_file = input_file.with_name(output_name)

        if output_file.resolve() == input_file.resolve():
            raise StyleConversionError(
                "Output file would equal input file; refusing to overwrite the source style.")

        return output_file

    def _validate_input_extension(self, input_file: Path) -> None:
        """Require a JSON input file extension."""
        if input_file.suffix.lower() != JSON_EXTENSION:
            raise StyleConversionError(
                f"Input file must have a {JSON_EXTENSION} extension: {input_file}")

    def _validate_output_suffix(self, output_suffix: str) -> None:
        """Reject suffixes that could produce unsafe or confusing paths."""
        if not output_suffix:
            raise StyleConversionError("Output suffix must not be empty.")

        if output_suffix == JSON_EXTENSION:
            raise StyleConversionError('Output suffix must not be ".json".')

        if output_suffix in {".", ".."}:
            raise StyleConversionError("Output suffix must not be '.' or '..'.")

        if "/" in output_suffix or "\\" in output_suffix:
            raise StyleConversionError("Output suffix must not contain path separators.")

        if "\x00" in output_suffix:
            raise StyleConversionError("Output suffix must not contain NUL bytes.")

        if not SAFE_SUFFIX_PATTERN.fullmatch(output_suffix):
            raise StyleConversionError(
                "Output suffix may contain only letters, numbers, '.', '-', and '_'.")


class ConversionParameterValidator:
    """Validate conversion settings before reading or writing output."""

    def validate(self, parameters: ConversionParameters, paths: ConversionPaths) -> None:
        """Validate parameters and derived output path.

        Args:
            parameters: User-supplied conversion settings.
            paths: Derived input/output paths.

        Raises:
            StyleConversionError: If a setting is missing, unsafe, or ambiguous.
        """
        self._validate_vector_source_map(parameters.vector_source_map)
        self._validate_glyphs_url(parameters.glyphs_url)
        self._validate_sprite_url(parameters.sprite_base_url)
        self._validate_output_file(paths.output_file, parameters.overwrite)

    def _validate_vector_source_map(self, vector_source_map: dict[str, str]) -> None:
        """Ensure vector source mappings are complete and filename-only."""
        if not vector_source_map:
            raise StyleConversionError("At least one vector source mapping is required.")

        for source_name, pmtiles_file in vector_source_map.items():
            if not source_name:
                raise StyleConversionError("Vector source mapping name must not be empty.")

            if not pmtiles_file:
                raise StyleConversionError(
                    f'PMTiles filename for vector source "{source_name}" must not be empty.')

            if pmtiles_file.startswith(PMTILES_SCHEME):
                raise StyleConversionError(
                    f'PMTiles value for vector source "{source_name}" should be a '
                    'filename, not a "pmtiles://" URL.')

            if not SAFE_PMTILES_FILENAME_PATTERN.fullmatch(pmtiles_file):
                raise StyleConversionError(
                    f'PMTiles value for vector source "{source_name}" must be a safe '
                    f'filename ending with "{PMTILES_EXTENSION}", not a path: {pmtiles_file}')

    def _validate_glyphs_url(self, glyphs_url: str) -> None:
        """Require a non-empty glyph URL pattern."""
        if not isinstance(glyphs_url, str) or not glyphs_url.strip():
            raise StyleConversionError("'glyphs_url' must be a non-empty string.")

    def _validate_sprite_url(self, sprite_base_url: str | None) -> None:
        """Validate an optional sprite URL override."""
        if sprite_base_url is None:
            return

        if not isinstance(sprite_base_url, str) or not sprite_base_url.strip():
            raise StyleConversionError("'sprite_url' must be a non-empty string if provided.")

    def _validate_output_file(self, output_file: Path, overwrite: bool) -> None:
        """Reject unsafe output destinations before conversion starts."""
        output_dir = output_file.parent

        if not output_dir.exists():
            raise StyleConversionError(f"Output directory does not exist: {output_dir}")

        if not output_dir.is_dir():
            raise StyleConversionError(f"Output parent is not a directory: {output_dir}")

        if output_file.exists() and not overwrite:
            raise StyleConversionError(
                f"Output file already exists: {output_file}. Use overwrite: true to replace it.")


class StyleStructureValidator:
    """Validate that the input style can be converted safely."""

    def validate(self, style: dict[str, Any], vector_source_map: dict[str, str]) -> None:
        """Validate supported root fields and sources.

        Args:
            style: Parsed MapLibre style object.
            vector_source_map: Mapping from source name to PMTiles filename.

        Raises:
            StyleConversionError: If the style contains unsupported or
                ambiguous source definitions.
        """
        sources = self._get_sources(style)
        self._validate_glyphs(style)
        self._validate_sprite(style)
        self._validate_sources(sources, vector_source_map)

    def _get_sources(self, style: dict[str, Any]) -> dict[str, Any]:
        """Return and validate the root-level sources object."""
        sources = style.get("sources")
        if sources is None:
            raise StyleConversionError('Missing required root-level "sources" object.')

        if not isinstance(sources, dict) or not sources:
            raise StyleConversionError('Root-level "sources" must be a non-empty object.')

        return sources

    def _validate_glyphs(self, style: dict[str, Any]) -> None:
        """Require a root glyphs URL so static replacement is explicit."""
        glyphs = style.get("glyphs")
        if glyphs is None:
            raise StyleConversionError('Missing required root-level "glyphs" entry.')

        if not isinstance(glyphs, str) or not glyphs.strip():
            raise StyleConversionError('Root-level "glyphs" must be a non-empty string.')

    def _validate_sprite(self, style: dict[str, Any]) -> None:
        """Validate the optional root sprite URL."""
        sprite = style.get("sprite")
        if sprite is not None and (not isinstance(sprite, str) or not sprite.strip()):
            raise StyleConversionError('Root-level "sprite" must be a non-empty string if present.')

    def _validate_sources(
            self, sources: dict[str, Any], vector_source_map: dict[str, str]
    ) -> None:
        """Validate every source and then verify vector-source mappings."""
        vector_source_names = []

        for source_name, source in sources.items():
            if not isinstance(source, dict):
                raise StyleConversionError(f'Source "{source_name}" must be an object.')

            source_type = source.get("type")
            if source_type not in SUPPORTED_SOURCE_TYPES:
                raise StyleConversionError(
                    f'Unsupported source type for source "{source_name}": {source_type}. '
                    f"Supported types are: {', '.join(sorted(SUPPORTED_SOURCE_TYPES))}.")

            if source_type == VECTOR_TYPE:
                self._validate_vector_source(source_name, source)
                vector_source_names.append(source_name)
            elif source_type == RASTER_TYPE:
                self._validate_raster_source(source_name, source)

        self._validate_vector_source_mappings(vector_source_names, vector_source_map)

    def _validate_vector_source_mappings(
            self, vector_source_names: list[str], vector_source_map: dict[str, str], ) -> None:
        """Ensure each style vector source has exactly one PMTiles mapping."""
        if not vector_source_names:
            raise StyleConversionError("Input style does not contain any vector sources.")

        style_source_names = set(vector_source_names)
        mapped_source_names = set(vector_source_map)

        missing_mappings = sorted(style_source_names - mapped_source_names)
        extra_mappings = sorted(mapped_source_names - style_source_names)

        if missing_mappings:
            raise StyleConversionError("Missing vector source mapping for style vector source(s): "
                                       f"{', '.join(missing_mappings)}")

        if extra_mappings:
            raise StyleConversionError(
                "Vector source mapping provided for source(s) not found in style: "
                f"{', '.join(extra_mappings)}")

    def _validate_vector_source(self, source_name: str, source: dict[str, Any]) -> None:
        """Validate a local-dev vector tile HTTP source."""
        if source.get("type") != VECTOR_TYPE:
            raise StyleConversionError(f'Vector source "{source_name}" must have type "vector".')

        tiles = source.get("tiles")
        if not isinstance(tiles, list) or not tiles:
            raise StyleConversionError(
                f'Vector source "{source_name}" "tiles" must be a non-empty list.')

        tile_url = tiles[0]
        if not isinstance(tile_url, str) or not HTTP_URL_PATTERN.match(tile_url):
            raise StyleConversionError(
                f'Vector source "{source_name}" tile URL must be an HTTP/HTTPS string.')

        if not TILE_COORD_PATTERN.search(tile_url):
            raise StyleConversionError(
                f'Vector source "{source_name}" must include a {{z}}/{{x}}/{{y}} pattern.')

    def _validate_raster_source(self, source_name: str, source: dict[str, Any]) -> None:
        """Validate a supported raster source before PMTiles conversion."""
        has_url = "url" in source
        has_tiles = "tiles" in source

        if not has_url and not has_tiles:
            raise StyleConversionError(
                f'Raster source "{source_name}" must contain a "url" or "tiles" property.')

        if has_url and has_tiles:
            raise StyleConversionError(
                f'Raster source "{source_name}" must not contain both "url" and "tiles"; '
                "the converter requires one unambiguous source.")

        if has_url:
            self._validate_raster_url_source(source_name, source["url"])
            return

        self._validate_raster_tiles_source(source_name, source["tiles"])

    def _validate_raster_url_source(self, source_name: str, source_url: Any) -> None:
        """Validate a raster source that uses a single URL."""
        if not isinstance(source_url, str) or not HTTP_URL_PATTERN.match(source_url):
            raise StyleConversionError(
                f'Raster source "{source_name}" "url" must be an HTTP/HTTPS string.')

    def _validate_raster_tiles_source(self, source_name: str, tiles: Any) -> None:
        """Validate a raster source that uses a tile URL array."""
        if not isinstance(tiles, list) or not tiles:
            raise StyleConversionError(
                f'Raster source "{source_name}" "tiles" must be a non-empty list.')

        tile_url = tiles[0]
        if not isinstance(tile_url, str) or not HTTP_URL_PATTERN.match(tile_url):
            raise StyleConversionError(
                f'Raster source "{source_name}" tile URL must be an HTTP/HTTPS string.')

        if not TILE_COORD_PATTERN.search(tile_url):
            raise StyleConversionError(
                f'Raster source "{source_name}" must include a {{z}}/{{x}}/{{y}} pattern.')


class AtomicStyleWriter:
    """Write converted style JSON without leaving partial output files."""

    def write(self, style: dict[str, Any], output_file: Path) -> None:
        """Atomically write a style JSON file.

        Args:
            style: Converted style object.
            output_file: Destination path.

        Raises:
            StyleConversionError: If the temporary write or replacement fails.
        """
        output_dir = output_file.parent
        temp_path = self._write_temp_file(style, output_dir)

        try:
            os.replace(temp_path, output_file)
        except OSError as exc:
            self._remove_temp_file(temp_path)
            raise StyleConversionError(
                f"Failed to write output file: {output_file}. {exc}") from exc

    def _write_temp_file(self, style: dict[str, Any], output_dir: Path) -> Path:
        """Write JSON to a temporary file in the destination directory."""
        temp_file = None

        try:
            temp_file = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=output_dir,
                delete=False, suffix=".tmp", )
            with temp_file:
                json.dump(style, temp_file, indent=DEFAULT_JSON_INDENT)
                temp_file.write("\n")
            return Path(temp_file.name)
        except OSError as exc:
            if temp_file is not None:
                self._remove_temp_file(Path(temp_file.name))

            raise StyleConversionError(
                f"Failed to write temporary output file in {output_dir}: {exc}") from exc

    def _remove_temp_file(self, temp_path: Path) -> None:
        """Best-effort cleanup of a temporary output file."""
        try:
            temp_path.unlink(missing_ok=True)
        except OSError:
            # Cleanup failure should not hide the primary conversion error.
            pass


class ArgumentParserFactory:
    """Create the command-line argument parser."""

    def create(self) -> argparse.ArgumentParser:
        """Build the CLI parser.

        Returns:
            Configured argument parser.
        """
        parser = argparse.ArgumentParser(
            description=("Convert a local-development MapLibre style JSON file to a "
                         "static-PMTiles deployment style JSON file."))
        parser.add_argument("config_file", type=Path,
            help="Path to the YAML configuration file, such as omt_prepare.yml.", )
        return parser


class ConfigLoader:
    """Load and validate conversion parameters from YAML."""

    def load(self, config_path: Path) -> ConversionParameters:
        """Read a config file and return conversion parameters.

        Relative input paths are resolved relative to the YAML config file, not
        the caller's current working directory. This makes GUI and CLI behavior
        predictable.

        Args:
            config_path: YAML configuration file.

        Returns:
            Conversion parameters.

        Raises:
            StyleConversionError: If the file cannot be read or the
                ``convert_style`` section is invalid.
        """
        full_config = self._read_yaml(config_path)
        config = self._get_convert_style_section(full_config)
        self._reject_unknown_keys(config)

        config_dir = config_path.resolve().parent

        input_file = self._required_path(config, "input_file", config_dir)
        output_suffix = self._required_string(config, "output_suffix")
        vector_sources = self._vector_sources(config)
        overwrite = self._optional_bool(config, "overwrite", default=False)
        glyphs_url = self._optional_string(config, "glyphs_url", DEFAULT_GLYPHS_URL)
        sprite_url = self._optional_nullable_string(config, "sprite_url")

        return ConversionParameters(input_file=input_file, vector_source_map=vector_sources,
            output_suffix=output_suffix, overwrite=overwrite, glyphs_url=glyphs_url,
            sprite_base_url=sprite_url, )

    def _read_yaml(self, config_path: Path) -> dict[str, Any]:
        """Read and parse the YAML root object."""
        if config_path.is_dir():
            raise StyleConversionError(f"Config path is a directory, not a file: {config_path}")

        try:
            with config_path.open("r", encoding="utf-8") as file_obj:
                full_config = yaml.safe_load(file_obj)
        except FileNotFoundError as exc:
            raise StyleConversionError(f"Config file does not exist: {config_path}") from exc
        except PermissionError as exc:
            raise StyleConversionError(f"Config file is not readable: {config_path}") from exc
        except OSError as exc:
            raise StyleConversionError(f"Failed to read config file: {config_path}. {exc}") from exc
        except yaml.YAMLError as exc:
            raise StyleConversionError(f"Failed to parse YAML file: {config_path}. {exc}") from exc

        if not isinstance(full_config, dict):
            raise StyleConversionError("YAML configuration root must be a dictionary.")

        return full_config

    def _get_convert_style_section(self, full_config: dict[str, Any]) -> dict[str, Any]:
        """Return the required convert_style section."""
        if STYLE_SECTION not in full_config:
            raise StyleConversionError(
                f'YAML configuration must contain a "{STYLE_SECTION}" root section.')

        config = full_config[STYLE_SECTION]
        if not isinstance(config, dict):
            raise StyleConversionError(f'The "{STYLE_SECTION}" section must be a dictionary.')

        return config

    def _reject_unknown_keys(self, config: dict[str, Any]) -> None:
        """Reject misspelled or unsupported config keys early."""
        unknown_keys = sorted(set(config) - ALLOWED_CONFIG_KEYS)
        if unknown_keys:
            raise StyleConversionError(
                f'Unknown "{STYLE_SECTION}" config key(s): {", ".join(unknown_keys)}')

    def _required_path(self, config: dict[str, Any], key: str, config_dir: Path) -> Path:
        """Read a required path string and resolve it relative to config."""
        raw_value = self._required_string(config, key)
        path = Path(raw_value).expanduser()

        if not path.is_absolute():
            path = config_dir / path

        return path

    def _required_string(self, config: dict[str, Any], key: str) -> str:
        """Read a required non-empty string."""
        value = config.get(key)
        if not isinstance(value, str) or not value.strip():
            raise StyleConversionError(
                f'Missing or invalid required "{STYLE_SECTION}.{key}" value; '
                "expected a non-empty string.")

        return value.strip()

    def _optional_string(self, config: dict[str, Any], key: str, default: str) -> str:
        """Read an optional non-empty string with a default."""
        value = config.get(key, default)
        if not isinstance(value, str) or not value.strip():
            raise StyleConversionError(
                f'Invalid "{STYLE_SECTION}.{key}" value; expected a non-empty string.')

        return value.strip()

    def _optional_nullable_string(self, config: dict[str, Any], key: str) -> str | None:
        """Read an optional string that may be omitted or null."""
        value = config.get(key)
        if value is None:
            return None

        if not isinstance(value, str) or not value.strip():
            raise StyleConversionError(
                f'Invalid "{STYLE_SECTION}.{key}" value; expected a non-empty string or null.')

        return value.strip()

    def _optional_bool(self, config: dict[str, Any], key: str, default: bool) -> bool:
        """Read an optional boolean without accepting truthy strings accidentally."""
        value = config.get(key, default)
        if not isinstance(value, bool):
            raise StyleConversionError(
                f'Invalid "{STYLE_SECTION}.{key}" value; expected true or false.')

        return value

    def _vector_sources(self, config: dict[str, Any]) -> dict[str, str]:
        """Read and normalize vector source mappings."""
        vector_sources = config.get("vector_sources")
        if not isinstance(vector_sources, Mapping) or not vector_sources:
            raise StyleConversionError(
                f'"{STYLE_SECTION}.vector_sources" must be a non-empty mapping '
                "of style source name to PMTiles filename.")

        normalized_sources: dict[str, str] = {}

        for raw_name, raw_file in vector_sources.items():
            if not isinstance(raw_name, str) or not raw_name.strip():
                raise StyleConversionError(f'Invalid "{STYLE_SECTION}.vector_sources" source name; '
                                           "expected a non-empty string.")

            if not isinstance(raw_file, str) or not raw_file.strip():
                raise StyleConversionError(
                    f'Invalid PMTiles filename for vector source "{raw_name}"; '
                    "expected a non-empty string.")

            normalized_sources[raw_name.strip()] = raw_file.strip()

        return normalized_sources


class CliWrapper:
    """CLI wrapper that parses config and runs the conversion workflow."""

    def __init__(
            self, parser_factory: ArgumentParserFactory, config_loader: ConfigLoader,
            orchestrator: StyleConversionOrchestrator, ) -> None:
        """Create the CLI wrapper.

        Args:
            parser_factory: Builds the command-line parser.
            config_loader: Loads conversion settings from YAML.
            orchestrator: Runs the conversion workflow.
        """
        self._parser_factory = parser_factory
        self._config_loader = config_loader
        self._orchestrator = orchestrator

    def run(self) -> int:
        """Run the command-line program.

        Returns:
            Process exit code.
        """
        parser = self._parser_factory.create()
        args = parser.parse_args()

        try:
            parameters = self._config_loader.load(args.config_file)
            output_file = self._orchestrator.run(parameters)
        except StyleConversionError as exc:
            parser.exit(status=1, message=f"❌ Error: {exc}\n")

        print(f"✅ Wrote static MapLibre style: {output_file}")
        return 0


def build_orchestrator() -> StyleConversionOrchestrator:
    """Build the production conversion orchestrator.

    Returns:
        Fully wired style-conversion orchestrator.
    """
    return StyleConversionOrchestrator(path_builder=OutputPathBuilder(),
        parameter_validator=ConversionParameterValidator(), reader=StyleJsonReader(),
        structure_validator=StyleStructureValidator(), converter=StyleConverter(),
        writer=AtomicStyleWriter(), )


def main() -> int:
    """Run the CLI entry point.

    Returns:
        Process exit code.
    """
    wrapper = CliWrapper(parser_factory=ArgumentParserFactory(), config_loader=ConfigLoader(),
        orchestrator=build_orchestrator(), )
    return wrapper.run()


if __name__ == "__main__":
    raise SystemExit(main())
