import json
import unittest
from copy import deepcopy
from pathlib import Path
from research.verification import verify_hypotheses
from research.engineering_rules import RULES


class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.a = json.loads((Path(__file__).resolve().parents[1] / 'examples/synthetic_inspection.json').read_text())
        self.a['imaging_context'] = dict(view_id='v', protocol_id='p', model_id='m')
        self.b = deepcopy(self.a)
        self.b['observed_at'] = '2026-02-01T12:00:00Z'
        response = dict(localization='Face', characterization='Predicted crack', hypotheses=[dict(mechanism='shear', supporting_evidence='Diagonal mask', conflicting_evidence='Unknown', required_evidence='Loads')], verification='Pending', conclusion='Uncertain')
        self.b['diagnosis'] = dict(image_id=self.b['damage_report']['image_id'], schema_valid=True, raw_response=json.dumps(response), response=response)

    def test_missing_evidence(self):
        r = verify_hypotheses(self.a, self.b, .5)
        self.assertEqual(r['hypotheses'][0]['evidence_requirements']['status'], 'insufficient_evidence')
        self.assertEqual(r['hypotheses'][0]['causal_verdict'], 'not_established')
        self.assertEqual(r['temporal_assessment']['scenarios'][0]['status'], 'consistent')

    def test_complete_references(self):
        r = verify_hypotheses(self.a, self.b, .5, dict.fromkeys(RULES['shear'], 'review-1'))
        self.assertEqual(r['hypotheses'][0]['evidence_requirements']['status'], 'ready_for_expert_review')
        self.assertEqual(r['hypotheses'][0]['causal_verdict'], 'not_established')

    def test_missing_diagnosis(self):
        self.b['diagnosis'] = None
        r = verify_hypotheses(self.a, self.b, .5)
        self.assertFalse(r['diagnosis_available'])
        self.assertEqual(r['hypotheses'], [])

    def test_incomparable(self):
        self.b['imaging_context'] = None
        r = verify_hypotheses(self.a, self.b, .5)
        self.assertFalse(r['temporal_assessment']['comparison']['comparable'])
        self.assertTrue(all(s['status']=='insufficient_evidence' for s in r['temporal_assessment']['scenarios']))

    def test_unknown_mechanism(self):
        response = self.b['diagnosis']['response']
        response['hypotheses'][0]['mechanism'] = 'possible shear damage'
        self.b['diagnosis']['raw_response'] = json.dumps(response)
        r = verify_hypotheses(self.a, self.b, .5)
        self.assertEqual(r['hypotheses'][0]['evidence_requirements']['status'], 'unknown_mechanism')

    def test_invalid_references(self):
        self.b['diagnosis'] = None
        with self.assertRaises(ValueError): verify_hypotheses(self.a, self.b, .5, {'load_history': True})

    def test_mechanics_assessment_included(self):
        self.b['structural_context'] = {'member_axis_deg': 0.0}
        r = verify_hypotheses(self.a, self.b, .5)
        mech = r['hypotheses'][0]['mechanics_assessment']
        self.assertEqual(mech['canonical_mechanism'], 'shear')
        self.assertEqual(mech['overall_consistency'], 'consistent')
