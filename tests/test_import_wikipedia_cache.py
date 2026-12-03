"""Offline acceptance and negative-path tests for the one-time cache importer."""
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from import_wikipedia_cache import import_cache


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'original.json'
        self.output = self.root / 'US_wikipedia.sqlite'
        self.data = {
            'schema_version': 2,
            'wikipedia': {
                'en:mount rainier': {'resolved_title': 'Mount Rainier', 'wikipedia_length': 100,
                                     'wikidata_id': 'Q1', 'missing': False, 'summary': 'Mt Rainier',
                                     'wikipedia_lat': None, 'disambiguation_links': []},
                'en:wrong name': {'resolved_title': 'Wrong name', 'missing': True,
                                  'wikidata_id': None, 'search_candidates': ['Other Name'],
                                  'search_complete': True, 'search_version': 3},
                'en:disambiguation': {'resolved_title': 'Disambiguation',
                                     'disambiguation': True, 'disambiguation_links': ['X', 'Y'],
                                     'missing': False},
                'fr:Étoile': {'resolved_title': 'Étoile', 'wikidata_id': 'Q2',
                              'extra_nested': {'a': [None, True, 3.5]}},
            },
            'wikidata': {
                'Q1': {'instance_of': ['Q10', 'Q20', 'Q10'], 'enwiki_title': 'Mount Rainier',
                       'wikidata_lat': None, 'wikidata_sitelink_count': 5},
                'Q2': {'instance_of': [], 'enwiki_title': None, 'wikidata_sitelink_count': 0},
            },
        }
        self.source.write_text(json.dumps(self.data, ensure_ascii=False), encoding='utf-8')

    def test_exact_roundtrip_and_projections(self):
        before = self.source.read_bytes()
        stats = import_cache(self.source, self.output)
        self.assertEqual(stats['wikipedia'], 4)
        self.assertEqual(stats['wikidata'], 2)
        self.assertEqual(self.source.read_bytes(), before)
        with sqlite3.connect(self.output) as db:
            self.assertEqual(dict(db.execute('SELECT key,value FROM cache_meta'))['import_complete'], '1')
            actual = {key: json.loads(payload) for key, payload in db.execute(
                'SELECT cache_key,payload_json FROM wikipedia')}
            self.assertEqual(actual, self.data['wikipedia'])
            self.assertEqual(set(db.execute('SELECT entity_qid,class_qid FROM wikidata_instance_of')),
                             {('Q1', 'Q10'), ('Q1', 'Q20')})
            self.assertEqual(db.execute('PRAGMA integrity_check').fetchone()[0], 'ok')

    def test_no_overwrite(self):
        import_cache(self.source, self.output)
        before = self.output.read_bytes()
        with self.assertRaises(FileExistsError):
            import_cache(self.source, self.output)
        self.assertEqual(before, self.output.read_bytes())

    def test_bad_source_leaves_no_published_database(self):
        self.data['wikidata']['Q1']['instance_of'] = 'Q10'
        self.source.write_text(json.dumps(self.data), encoding='utf-8')
        with self.assertRaises(ValueError):
            import_cache(self.source, self.output)
        self.assertFalse(self.output.exists())
        self.assertFalse(list(self.root.glob('.*.import-*.sqlite')))

    def test_rejects_uninitialized_directory(self):
        with self.assertRaises(ValueError):
            import_cache(self.source, self.root / 'nonexistent' / 'cache.sqlite')

    def test_missing_and_bad_json(self):
        self.source.unlink()
        with self.assertRaises(ValueError):
            import_cache(self.source, self.output)
        self.source.write_text('{bad')
        with self.assertRaises(ValueError):
            import_cache(self.source, self.output)
        self.assertFalse(self.output.exists())


if __name__ == '__main__':
    unittest.main()
