"""Integration tests using synthetic upstream reports and explicit labels."""
import json
import unittest
from copy import deepcopy
from pathlib import Path
from research.verification import verify_hypotheses
from research.evaluation import evaluate_cases


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.a = json.loads((Path(__file__).resolve().parents[1] / 'examples/synthetic_inspection.json').read_text())
        self.a['imaging_context'] = dict(view_id='v', protocol_id='p', model_id='m')
        self.b = deepcopy(self.a)
        self.b['observed_at'] = '2026-02-01T12:00:00Z'
        self.b['damage_report']['image_id'] = 'later.png'
        self.b['damage_report']['damage'].update(crack_pixels=10, crack_area_percent=40.0)
        response = dict(localization='Face', characterization='Predicted crack', hypotheses=[dict(mechanism='shear', supporting_evidence='Predicted mask', conflicting_evidence='Unknown', required_evidence='Loads')], verification='Pending', conclusion='Uncertain')
        self.b['diagnosis'] = dict(image_id='later.png', schema_valid=True, raw_response=json.dumps(response), response=response)

    def case(self, cid, comparable, scenario, statuses):
        assessment = verify_hypotheses(self.a, self.b, .5)
        # Exercise the JSON boundary used by future experiment scripts.
        return dict(case_id=cid, assessment=json.loads(json.dumps(assessment, allow_nan=False)), expected=dict(comparable=comparable, scenario=scenario, evidence_statuses=statuses))

    def test_increasing_pipeline(self):
        case = self.case('increase', True, 'increasing', {'shear': 'insufficient_evidence'})
        result = evaluate_cases([case])
        self.assertEqual(case['assessment']['temporal_assessment']['comparison']['changes']['coverage_percentage_points'], 20)
        self.assertEqual(result['scenario_accuracy'], 1)
        self.assertEqual(result['evidence_status_agreement'], 1)
        self.assertEqual(result['causal_abstention_rate'], 1)

    def test_mixed_batch(self):
        first = self.case('increase', True, 'increasing', {'shear': 'insufficient_evidence'})
        self.b['imaging_context'] = None
        second = self.case('unknown', False, 'insufficient_evidence', {'shear': 'insufficient_evidence'})
        result = evaluate_cases([first, second])
        self.assertEqual((result['cases'], result['comparability_accuracy'], result['scenario_accuracy']), (2, 1, 1))
        self.assertIsNone(second['assessment']['temporal_assessment']['comparison']['changes'])

    def test_missing_diagnosis(self):
        self.b['diagnosis'] = None
        result = evaluate_cases([self.case('no-diagnosis', True, 'increasing', {})])
        self.assertEqual(result['scenario_accuracy'], 1)
        self.assertIsNone(result['causal_abstention_rate'])

    def test_mismatched_diagnosis_rejected(self):
        self.b['diagnosis']['image_id'] = 'wrong.png'
        with self.assertRaises(ValueError):
            self.case('invalid', True, 'increasing', {})

    def test_inputs_unchanged(self):
        before = deepcopy((self.a, self.b))
        self.case('immutable', True, 'increasing', {'shear': 'insufficient_evidence'})
        self.assertEqual((self.a, self.b), before)
