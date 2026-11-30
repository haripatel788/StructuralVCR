import unittest
from copy import deepcopy
from research.evaluation import evaluate_cases
from research.verification import verify_hypotheses

class EvaluationTests(unittest.TestCase):
    def setUp(self):
        from test_verification import VerificationTests as Fixture
        fixture = Fixture()
        fixture.setUp()
        self.case = dict(case_id='synthetic-1', assessment=verify_hypotheses(fixture.a, fixture.b, .5), expected=dict(comparable=True, scenario='stable', evidence_statuses={'shear':'insufficient_evidence'}))
    def test_agreement(self):
        r = evaluate_cases([self.case])
        for key in ('comparability_accuracy','scenario_accuracy','evidence_status_agreement','causal_abstention_rate'):
            self.assertEqual(r[key], 1)
    def test_disagreement(self):
        self.case['expected']['scenario'] = 'increasing'
        self.assertEqual(evaluate_cases([self.case])['scenario_accuracy'], 0)
    def test_missing_mechanism(self):
        self.case['assessment']['hypotheses'] = []
        self.assertEqual(evaluate_cases([self.case])['evidence_status_agreement'], 0)
    def test_failed(self):
        self.case['assessment'] = None
        r = evaluate_cases([self.case])
        self.assertEqual((r['failed'],r['scenario_accuracy'],r['evidence_status_agreement']), (1,0,0))
    def test_duplicate(self):
        with self.assertRaises(ValueError): evaluate_cases([self.case, deepcopy(self.case)])
    def test_empty(self):
        self.assertIsNone(evaluate_cases([])['scenario_accuracy'])
    def test_invalid_label(self):
        self.case['expected']['comparable'] = False
        with self.assertRaises(ValueError): evaluate_cases([self.case])

