"""Regression checks for the consolidated geo-vector command namespace."""
from __future__ import annotations

import ast
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from geo_framework.documentation_provider import DocumentationProvider
from GeoVectorTools.commands import main, registry


class CLIMigrationTests(unittest.TestCase):
    """Check static metadata, argument declarations, and small real operations."""

    def test_argument_declarations(self) -> None:
        """Every original operation-specific argument declaration is preserved."""
        baseline = json.loads(Path(__file__).with_name('cli_arguments_baseline.json').read_text())
        self.assertEqual(set(baseline), {spec.name for spec in registry.commands})
        root = Path(__file__).resolve().parents[2]
        for spec in registry.commands:
            with self.subTest(command=spec.name):
                module = spec.target.split(':')[0]
                tree = ast.parse((root / (module.replace('.', '/') + '.py')).read_text())
                cls = next(n for n in tree.body if isinstance(n, ast.ClassDef))
                add = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == 'add_arguments')
                domain = next(n.module for n in add.body if isinstance(n, ast.ImportFrom))
                source = ast.parse((root / (domain.replace('.', '/') + '.py')).read_text())
                function = next(n for n in source.body if isinstance(n, ast.FunctionDef) and n.name == 'add_cli_arguments')
                self.assertEqual([ast.unparse(n) for n in function.body[1:]], baseline[spec.name])

    def test_help_references(self) -> None:
        """Every command resolves to its exact packaged documentation entry."""
        provider = DocumentationProvider.from_packages({'GeoVectorTools': 'GeoVectorTools'})
        for spec in registry.commands:
            with self.subTest(command=spec.name):
                self.assertEqual(provider.resolve_command(f'geo-vector {spec.name}'), spec.help_ref)
                self.assertTrue(provider.get_help_text(spec.help_ref))

    def test_lazy_help(self) -> None:
        """Top-level help does not load geographic or command adapter modules."""
        code = '''
import sys
from GeoVectorTools.commands import main
assert main(['--help']) == 0
assert not any(name.startswith('GeoVectorTools.cli_commands.') for name in sys.modules)
assert not any(name in sys.modules for name in ('fiona', 'rasterio', 'geopandas', 'osmium', 'psycopg', 'PySide6'))
'''
        result = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_empty_geopackage(self) -> None:
        """The low-resolution bypass creates a valid empty water layer."""
        import fiona

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            output = path / 'water.gpkg'
            self.assertEqual(main(['osm_to_gpkg', str(path / 'missing.pbf'), str(output),
                                   '--empty-layer', 'MultiPolygon', '--name', 'water',
                                   '--t-srs', 'EPSG:4326']), 0)
            with fiona.open(output, layer='water') as layer:
                self.assertEqual(len(layer), 0)
                self.assertEqual(layer.schema['geometry'], 'MultiPolygon')

    def test_duplicate_score(self) -> None:
        """An actual enrichment operation runs through the new dispatcher."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            source, output = path / 'features.csv', path / 'score.csv'
            source.write_text('osm_id,name\n1,Rainier\n2,rainier\n3,Mount Rainier\n')
            self.assertEqual(main(['duplicate_score', '--input', str(source), '--output', str(output)]), 0)
            self.assertEqual(output.read_text().splitlines(),
                             ['osm_id,name,duplicate_count', '1,Rainier,2', '2,rainier,2'])

    def test_failure_status(self) -> None:
        """Invalid arguments and expected domain failures remain nonzero."""
        self.assertEqual(main(['extract_gpkg']), 2)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            self.assertEqual(main(['osm_to_gpkg', str(path / 'missing.pbf'), str(path / 'bad.gpkg'),
                                   '--layer', 'multipolygons', '--include', 'a/natural=water']), 1)


if __name__ == '__main__':
    unittest.main()
