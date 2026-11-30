"""Evaluate agreement with independent case annotations, not causal accuracy."""
from collections import Counter

SCENARIOS = {'stable', 'increasing', 'decreasing', 'insufficient_evidence'}
STATUSES = {'insufficient_evidence', 'ready_for_expert_review', 'unknown_mechanism'}


def evaluate_cases(cases):
    """Each case contains case_id, assessment and independent expected labels.

    Expected evidence statuses are keyed by exact mechanism name.
    Missing or extra predicted mechanisms count as disagreements.
    """
    seen = set()
    counts = Counter()
    for case in cases:
        cid = case['case_id']
        if not isinstance(cid, str) or not cid.strip() or cid in seen:
            raise ValueError('Expected unique nonempty case_id')
        seen.add(cid)
        expected = case['expected']
        comparable = expected['comparable']
        scenario = expected['scenario']
        statuses = expected['evidence_statuses']
        if type(comparable) is not bool or scenario not in SCENARIOS or comparable != (scenario != 'insufficient_evidence'):
            raise ValueError('Invalid expected temporal labels')
        if not isinstance(statuses, dict) or any(not isinstance(k, str) or not k.strip() or v not in STATUSES for k,v in statuses.items()):
            raise ValueError('Invalid expected evidence statuses')
        assessment = case['assessment']
        counts['cases'] += 1
        if assessment is None:
            counts['failed'] += 1
            counts['evidence_total'] += len(statuses)
            continue
        temporal = assessment['temporal_assessment']
        actual = temporal['comparison']['comparable']
        rows = temporal['scenarios']
        matched = [s['name'] for s in rows if s['status'] == 'consistent']
        if type(actual) is not bool or len(rows) != 3 or {s['name'] for s in rows} != SCENARIOS - {'insufficient_evidence'}:
            raise ValueError('Invalid temporal assessment')
        if actual and (len(matched) != 1 or any(s['status'] not in ('consistent','conflicting') for s in rows)) or not actual and any(s['status'] != 'insufficient_evidence' for s in rows):
            raise ValueError('Inconsistent scenario assessment')
        predicted = matched[0] if actual else 'insufficient_evidence'
        counts['comparability_correct'] += actual == comparable
        counts['scenario_correct'] += predicted == scenario
        predicted_statuses = {}
        for h in assessment['hypotheses']:
            name = h['hypothesis']['mechanism']
            status = h['evidence_requirements']['status']
            if name in predicted_statuses or status not in STATUSES:
                raise ValueError('Duplicate mechanism or invalid status')
            predicted_statuses[name] = status
            counts['hypotheses'] += 1
            counts['unestablished_verdicts'] += h['causal_verdict'] == 'not_established'
        keys = statuses.keys() | predicted_statuses.keys()
        counts['evidence_total'] += len(keys)
        counts['evidence_correct'] += sum(k in statuses and k in predicted_statuses and statuses[k] == predicted_statuses[k] for k in keys)
    def rate(n,d):
        return counts[n]/counts[d] if counts[d] else None
    return dict(cases=counts['cases'], failed=counts['failed'],
                comparability_accuracy=rate('comparability_correct','cases'),
                scenario_accuracy=rate('scenario_correct','cases'),
                evidence_status_agreement=rate('evidence_correct','evidence_total'),
                evidence_labels=counts['evidence_total'], hypotheses=counts['hypotheses'],
                causal_abstention_rate=rate('unestablished_verdicts','hypotheses'),
                limitation='Annotation agreement and abstention only; not causal or structural safety validation.')
