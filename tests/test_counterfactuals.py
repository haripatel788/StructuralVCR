import copy
import json
import unittest
from pathlib import Path
from research.counterfactuals import build_scenarios


class ScenarioTests(unittest.TestCase):
    def setUp(self):
        self.a = json.loads((Path(__file__).resolve().parents[1] / 'examples/synthetic_inspection.json').read_text())
        self.a['imaging_context'] = dict(view_id='a', protocol_id='p', model_id='m')
        self.b = copy.deepcopy(self.a)
        self.b['observed_at'] = '2026-02-01T12:00:00Z'

    def statuses(self, tolerance=1):
        return [s['status'] for s in build_scenarios(self.a, self.b, tolerance)['scenarios']]

    def change(self, n):
        self.b['damage_report']['damage'].update(crack_pixels=n, crack_area_percent=n*4.0)

    def test_stable(self):
        self.assertEqual(self.statuses(), ['consistent', 'conflicting', 'conflicting'])

    def test_increasing(self):
        self.change(6)
        self.assertEqual(self.statuses(), ['conflicting', 'consistent', 'conflicting'])

    def test_decreasing(self):
        self.change(4)
        self.assertEqual(self.statuses(), ['conflicting', 'conflicting', 'consistent'])

    def test_boundary(self):
        self.change(6)
        self.assertEqual(self.statuses(4)[0], 'consistent')

    def test_unknown(self):
        self.b['imaging_context'] = None
        self.assertEqual(self.statuses(), ['insufficient_evidence']*3)

    def test_invalid_tolerance(self):
        for value in (-1, float('nan'), True, 100):
            with self.assertRaises(ValueError): self.statuses(value)
