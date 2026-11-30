"""Run CPU-only verification on a JSON manifest of inspection pairs."""
import argparse
import json
from pathlib import Path
from research.verification import verify_hypotheses
from research.evaluation import evaluate_cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    cases = json.loads(args.manifest.read_text())
    if not isinstance(cases, list) or not cases:
        parser.error('Manifest must be a nonempty array')
    seen = set()
    for case in cases:
        cid = case['case_id']
        if not isinstance(cid, str) or not cid.strip() or cid in seen:
            parser.error('Case identifiers must be unique nonempty strings')
        seen.add(cid)
    annotated = ['expected' in c for c in cases]
    if any(annotated) and not all(annotated):
        parser.error('Supply expected labels for all cases or none')
    if all(annotated):
        evaluate_cases([dict(case_id=c['case_id'], expected=c['expected'], assessment=None) for c in cases])
    args.output.mkdir(parents=True, exist_ok=False)
    results = []
    with (args.output / 'assessments.jsonl').open('x') as stream:
        for case in cases:
            row = dict(case_id=case['case_id'], assessment=None)
            if 'expected' in case:
                row['expected'] = case['expected']
            try:
                row['assessment'] = verify_hypotheses(case['previous'], case['current'], case['tolerance_pp'], case.get('reviewed_evidence'))
                if 'expected' in row:
                    evaluate_cases([row])
            except (ValueError, TypeError, KeyError) as exc:
                row['assessment'] = None
                row['error'] = str(exc)
            results.append(row)
            stream.write(json.dumps(row, allow_nan=False) + '\n')
    summary = dict(cases=len(results), failed=sum(r['assessment'] is None for r in results), evaluation=evaluate_cases(results) if all(annotated) else None)
    (args.output / 'summary.json').write_text(json.dumps(summary, indent=2, allow_nan=False)+'\n')
    print(json.dumps(summary, indent=2))
    return int(summary['failed'] > 0)


if __name__ == '__main__':
    raise SystemExit(main())
