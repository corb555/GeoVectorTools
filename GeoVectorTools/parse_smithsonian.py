#!/usr/bin/env python3
"""Convert Smithsonian Global Volcanism Program KML placemarks to CSV.

The source is the Quaternary Volcanoes KML supplied by the Smithsonian GVP:
https://volcano.si.edu/ge/PlacemarkLinks.cfm

python parse_smithsonian.py \
  data/external/GVP_volcanoes.kml \
  data/external/gvp_volcanoes.csv
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
import re
import sys
import tempfile
import os

from bs4 import BeautifulSoup
from lxml import etree


KML_NAMESPACE = "http://www.opengis.net/kml/2.2"
CSV_COLUMNS = (
    "gvp_id", "name", "latitude", "longitude", "country", "province",
    "landform", "volcano_type", "elevation_m", "summary",
)


def parse_kml(input_path: Path) -> list[dict]:
    """Extract volcano attributes from a Smithsonian KML document.

    Args:
        input_path: Path to the Smithsonian GVP KML file.

    Returns:
        Volcano attribute dictionaries in source order.

    Raises:
        ValueError: If the input is not a usable KML document.
        OSError: If the input cannot be read.
    """
    raw_bytes = input_path.read_bytes()
    if not raw_bytes.strip():
        raise ValueError(f"Input KML file is empty: {input_path}")

    try:
        # Parse the original bytes to honor the XML document's declared encoding.
        root = etree.fromstring(raw_bytes, parser=etree.XMLParser(no_network=True, resolve_entities=False))
    except etree.XMLSyntaxError as exc:
        raise ValueError(f"Malformed KML/XML in '{input_path}': {exc}") from exc

    if etree.QName(root).localname != "kml":
        raise ValueError(f"Expected a KML root element in '{input_path}', found '{root.tag}'.")

    # Use local names to accommodate both namespaced and non-namespaced KML.
    placemarks = root.xpath(".//*[local-name()='Placemark']")
    if not placemarks:
        raise ValueError(f"No KML Placemark elements found in '{input_path}'.")

    records = []
    for placemark in placemarks:
        def child_text(name: str) -> str | None:
            values = placemark.xpath(f"./*[local-name()='{name}']/text()")
            return str(values[0]).strip() if values else None

        coords_nodes = placemark.xpath(
            ".//*[local-name()='Point']/*[local-name()='coordinates']/text()"
        )
        if not coords_nodes:
            continue

        parts = str(coords_nodes[0]).strip().split(",")
        try:
            lon, lat = float(parts[0]), float(parts[1])
        except (IndexError, ValueError):
            continue

        if not (-180 <= lon <= 180 and -90 <= lat <= 90):
            continue

        desc_html = child_text("description") or ""
        soup = BeautifulSoup(desc_html, "html.parser")

        def matched(pattern: str) -> str | None:
            result = re.search(pattern, desc_html, flags=re.IGNORECASE)
            return result.group(1).strip() if result else None

        volcano_id = matched(r"vn=(\d+)")
        landform = matched(r"Landform:</b>\s*([^<\n\r]+)")
        volcano_type = matched(r"Volcano type:</b>\s*([^<\n\r]+)")
        elevation = matched(r"Elevation:</b>\s*(-?\d+)\s*m")

        country = province = None
        region = soup.find("font", size="5")
        if region:
            location_parts = [
                part.strip() for part in region.get_text(separator="\n").splitlines()
                if part.strip()
            ]
            country = location_parts[0] if location_parts else None
            province = location_parts[1] if len(location_parts) > 1 else None

        paragraph = soup.find("p", align="justify")
        summary = " ".join(paragraph.get_text().split()) if paragraph else None

        records.append({
            "gvp_id": int(volcano_id) if volcano_id else None,
            "name": child_text("name"),
            "latitude": lat,
            "longitude": lon,
            "country": country,
            "province": province,
            "landform": landform,
            "volcano_type": volcano_type,
            "elevation_m": int(elevation) if elevation else None,
            "summary": summary,
        })

    if not records:
        raise ValueError(f"No usable volcano Point placemarks found in '{input_path}'.")
    return records


def write_csv(output_path: Path, records: list[dict]) -> None:
    """Write records to CSV, replacing the destination only after success.

    Args:
        output_path: Destination CSV file.
        records: Parsed volcano records.
    """
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", newline="", encoding="utf-8", suffix=".csv",
            prefix=".smithsonian_", dir=output_path.parent, delete=False,
        ) as stream:
            temporary_path = Path(stream.name)
            writer = csv.DictWriter(stream, fieldnames=CSV_COLUMNS)
            writer.writeheader()
            writer.writerows(records)
        os.replace(temporary_path, output_path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    """Run the Smithsonian KML-to-CSV converter.

    Args:
        argv: Optional command-line arguments for testing.

    Returns:
        Process exit code: zero on success, one on failure.
    """
    parser = argparse.ArgumentParser(description="Convert Smithsonian GVP KML to CSV.")
    parser.add_argument("input_kml", type=Path, help="Smithsonian GVP source KML file")
    parser.add_argument("output_csv", type=Path, help="Destination CSV file")
    args = parser.parse_args(argv)

    try:
        if not args.input_kml.is_file():
            raise FileNotFoundError(f"Input KML file not found: {args.input_kml}")
        if args.input_kml.resolve() == args.output_csv.resolve():
            raise ValueError("Input and output paths must differ.")
        if not args.output_csv.parent.is_dir():
            raise FileNotFoundError(f"Output directory not found: {args.output_csv.parent}")

        print(f"Reading {args.input_kml}...")
        records = parse_kml(args.input_kml)
        write_csv(args.output_csv, records)
        print(f"Saved {len(records)} volcano records to {args.output_csv}")
        return 0
    except (OSError, ValueError, csv.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
