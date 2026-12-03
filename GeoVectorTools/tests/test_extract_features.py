import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from GeoVectorTools.extract_features import ExtractionError, build_sql, load_spec, parse_bbox
from GeoVectorTools.feature_normalization import normalize_field


class ExtractionContractTests(unittest.TestCase):
    def test_bbox_rejects_invalid(self):
        for bbox in ('-120,40,-121,45', 'nan,1,2,3', '0,0,180,100', '1,2,3'):
            with self.subTest(bbox=bbox), self.assertRaises(ExtractionError):
                parse_bbox(bbox)

    def test_spec_and_query(self):
        p = Path(__file__).parent / 'omt_peaks_2.yml'
        relation, identity, fields, tags = load_spec(p)
        self.assertEqual(relation, 'features.peaks')
        self.assertEqual(identity, 'osm_id')
        self.assertEqual(tags, ['ele','wikipedia','wikidata'])
        sql, names, params = build_sql(relation, identity, fields, tags)
        self.assertIn('ST_Intersects(src."original_way"', sql)
        self.assertNotIn('prominence', sql)
        self.assertEqual(names.count('name'), 1)
        self.assertEqual(params, tags)

    def test_faults_have_no_tags(self):
        _, key, _, tags = load_spec(Path(__file__).parent/'omt_faults_2.yml')
        self.assertEqual((key, tags), ('fault_id', []))

    def test_normalization(self):
        self.assertEqual(normalize_field('ele', '1000 ft'), (304.8, False))
        self.assertEqual(normalize_field('ele', 'bad'), (None, True))
        self.assertEqual(normalize_field('population', '12,000'), (12000, False))
        self.assertEqual(normalize_field('ele', None), (None, False))

    def test_rejects_sneaky_prominence(self):
        import yaml
        p=Path(__file__).parent/'omt_peaks_2.yml'
        config=yaml.safe_load(p.read_text())
        config['layers'][0]['extraction']['profiles']['base_features']['tag_fields'].append('prominence')
        with tempfile.TemporaryDirectory() as tmp:
            filename=Path(tmp)/'invalid.yml'
            filename.write_text(yaml.safe_dump(config))
            with self.assertRaisesRegex(ExtractionError,'Downstream-owned'):
                load_spec(filename)


if __name__ == '__main__':
    unittest.main()
