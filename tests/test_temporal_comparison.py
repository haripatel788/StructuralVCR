import json
import unittest
from copy import deepcopy
from pathlib import Path
from research.temporal_comparison import compare_inspections

class TemporalTests(unittest.TestCase):
    def setUp(self):
        self.a = json.loads((Path(__file__).resolve().parents[1]/'examples/synthetic_inspection.json').read_text())
        self.a['imaging_context'] = dict(view_id='face-a', protocol_id='p1', model_id='m1')
        self.b = deepcopy(self.a)
        self.b['observed_at'] = '2026-01-02T12:00:00Z'
        self.b['damage_report']['image_id'] = 'later.png'
    def test_change(self):
        self.b['damage_report']['damage'].update(crack_pixels=6, crack_area_percent=24.0)
        r = compare_inspections(self.a,self.b)
        self.assertTrue(r['comparable'])
        self.assertEqual(r['elapsed_days'],1)
        self.assertEqual(r['changes']['coverage_percentage_points'],4)
    def test_missing_context(self):
        self.b['imaging_context']=None
        self.assertIsNone(compare_inspections(self.a,self.b)['changes'])
    def test_protocol(self):
        self.b['imaging_context']['protocol_id']='p2'
        self.assertFalse(compare_inspections(self.a,self.b)['comparable'])
    def test_threshold(self):
        self.b['damage_report']['damage']['threshold']=.7
        self.assertFalse(compare_inspections(self.a,self.b)['comparable'])
    def test_region(self):
        self.b['region_id']='other'
        with self.assertRaises(ValueError): compare_inspections(self.a,self.b)
    def test_order(self):
        with self.assertRaises(ValueError): compare_inspections(self.b,self.a)
    def test_axial_angle(self):
        self.a['damage_report']['damage']['dominant_orientation_deg']=179
        self.b['damage_report']['damage']['dominant_orientation_deg']=1
        self.assertEqual(compare_inspections(self.a,self.b)['changes']['orientation_difference_deg'],2)
