import json
import unittest
from pathlib import Path
from research.engineering_rules import assess_requirements, RULES

class RuleTests(unittest.TestCase):
    def setUp(self):
        self.record = json.loads((Path(__file__).resolve().parents[1] / 'examples/synthetic_inspection.json').read_text())
    def test_geometry_not_cause(self):
        self.assertEqual(assess_requirements(self.record, 'shear')['status'], 'insufficient_evidence')
    def test_partial(self):
        result = assess_requirements(self.record, 'flexure', {'load_history':'review-1'})
        self.assertNotIn('load_history', result['missing_evidence'])
        self.assertEqual(result['status'], 'insufficient_evidence')
    def test_complete(self):
        for mechanism, keys in RULES.items():
            result = assess_requirements(self.record, mechanism, dict.fromkeys(keys, 'review-1'))
            self.assertEqual(result['status'], 'ready_for_expert_review')
    def test_unknown(self):
        self.assertEqual(assess_requirements(self.record, 'other')['status'], 'unknown_mechanism')
    def test_fatigue_and_delamination_rules(self):
        self.assertEqual(assess_requirements(self.record, 'fatigue')['status'], 'insufficient_evidence')
        self.assertEqual(assess_requirements(self.record, 'delamination')['status'], 'insufficient_evidence')
    def test_invalid_reference(self):
        with self.assertRaises(ValueError): assess_requirements(self.record, 'shear', {'load_history': True})
    def test_invalid_record(self):
        with self.assertRaises(ValueError): assess_requirements({}, 'shear')
