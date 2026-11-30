import json
import unittest
from pathlib import Path
from research.structural_evidence import validate_inspection

class InspectionTests(unittest.TestCase):
    def setUp(self):
        self.record = json.loads((Path(__file__).resolve().parents[1] / 'examples/synthetic_inspection.json').read_text())
    def test_valid(self):
        result = validate_inspection(self.record)
        self.assertEqual(result['evidence']['damage']['crack_pixels'], 5)
        self.assertIsNone(result['diagnosis'])
    def test_missing_region(self):
        del self.record['region_id']
        with self.assertRaises(ValueError): validate_inspection(self.record)
    def test_timestamp(self):
        self.record['observed_at'] = '2026-01-01'
        with self.assertRaises(ValueError): validate_inspection(self.record)
    def test_geometry(self):
        self.record['damage_report']['damage']['crack_pixels'] = 99
        with self.assertRaises(ValueError): validate_inspection(self.record)
    def test_imaging(self):
        self.record['imaging_context'] = True
        with self.assertRaises(ValueError): validate_inspection(self.record)
    def test_diagnosis(self):
        response = dict(localization='Unknown', characterization='Predicted crack', hypotheses=[], verification='Missing context', conclusion='Uncertain')
        self.record['diagnosis'] = dict(image_id=self.record['damage_report']['image_id'], schema_valid=True, raw_response=json.dumps(response), response=response)
        self.assertEqual(validate_inspection(self.record)['diagnosis'], response)
        self.record['diagnosis']['image_id'] = 'wrong.png'
        with self.assertRaises(ValueError): validate_inspection(self.record)
    def test_invalid_diagnosis(self):
        self.record['diagnosis'] = dict(image_id=self.record['damage_report']['image_id'], schema_valid=True, raw_response='bad')
        with self.assertRaises(ValueError): validate_inspection(self.record)
    def test_no_alias(self):
        result = validate_inspection(self.record)
        result['evidence']['damage']['bounding_box']['x'] = 99
        self.assertEqual(self.record['damage_report']['damage']['bounding_box']['x'], 0)
