"""Offline Step 3B smoke and failure-path tests. No Wikimedia requests."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from import_wikipedia_cache import import_cache

ROOT = Path(__file__).resolve().parent

class IntegrationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        pkg = self.root / 'GeoVectorTools'
        pkg.mkdir()
        (pkg / '__init__.py').write_text('')
        for source, target in ((ROOT/'wikipedia_3.py', 'wikipedia.py'),
                               (ROOT/'cache_wikipedia_5.py', 'cache_wikipedia.py'),
                               (ROOT/'wiki_cache_repository.py', 'wiki_cache_repository.py')):
            (pkg / target).write_bytes(source.read_bytes())
        self.db = self.root / 'US_wikipedia.sqlite'
        self.json = self.root / 'cache.json'
        self.original = {'schema_version': 2,
          'wikipedia': {
             'en:mount rainier': {'resolved_title':'Mount Rainier', 'missing':False,
               'disambiguation':False,'disambiguation_links':[],'wikidata_id':'Q1',
               'wikipedia_length':100,'wikipedia_links':25,'summary':'Test',
               'wikipedia_lat':47.,'wikipedia_lon':-122.},
          },
          'wikidata': {'Q1': {'enwiki_title':'Mount Rainier', 'instance_of':['Q8502'],
                             'wikidata_lat':47.,'wikidata_lon':-122.,
                             'wikidata_sitelink_count':10}}}
        self.json.write_text(json.dumps(self.original))
        import_cache(self.json, self.db)
        self.csv = self.root / 'input.csv'
        self.csv.write_text('name,subclass,wikipedia,wikidata\nMount Rainier,mountain,en:Mount Rainier,Q1\n')
        self.yaml = self.root / 'preprocess.yml'
        self.yaml.write_text('augment_context: {}\nnormalize_phrases: {}\n')
        self.marker = self.root / 'done.marker'

    def run_cli(self, *extra):
        env = dict(os.environ)
        env['PYTHONPATH'] = f'{self.root}:{ROOT}'
        cmd = [sys.executable, '-m', 'GeoVectorTools.cache_wikipedia',
          '--input', str(self.csv), '--cache-file', str(self.db),
          '--preprocessing-config', str(self.yaml), '--name-col', 'name',
          '--category-col', 'subclass', '--project', 'Test', '--email', 'example@example.org',
          '--marker-file', str(self.marker), *extra]
        return subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=30)

    def test_warm_read_only_never_creates_marker(self):
        before = self.db.read_bytes()
        result = self.run_cli('--verify-cache-only')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('cache validation complete', result.stdout)
        self.assertEqual(before, self.db.read_bytes())
        self.assertFalse(self.marker.exists())

    def test_unexpected_wikipedia_miss_fails_before_http(self):
        self.csv.write_text('name,subclass,wikipedia,wikidata\nUnknown,mountain,en:Unknown,Q1\n')
        result = self.run_cli('--verify-cache-only')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('cache misses', result.stderr)
        self.assertFalse(self.marker.exists())

    def test_unexpected_wikidata_miss_fails_before_http(self):
        self.csv.write_text('name,subclass,wikipedia,wikidata\nMount Rainier,mountain,en:Mount Rainier,Q999\n')
        result = self.run_cli('--verify-cache-only')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('cache miss', result.stderr)

    def test_missing_db_fails_and_does_not_initialize(self):
        self.db.unlink()
        result = self.run_cli('--verify-cache-only')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('does not exist', result.stderr)
        self.assertFalse(self.db.exists())

    def test_normal_warm_cache_writes_only_marker(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.marker.exists())
        self.assertIn('CacheWikipedia complete', result.stdout)

if __name__ == '__main__':
    unittest.main()
