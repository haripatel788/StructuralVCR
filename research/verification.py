"""Combine measurement scenarios and evidence inventories without causal verdicts."""
from .structural_evidence import validate_inspection
from .counterfactuals import build_scenarios
from .engineering_rules import assess_requirements
from .mechanics_models import assess_mechanics_consistency


def verify_hypotheses(previous, current, tolerance_pp, reviewed_evidence=None):
    """Assess current diagnostic hypotheses; mechanism names must match rules exactly."""
    inspection = validate_inspection(current)
    scenarios = build_scenarios(previous, current, tolerance_pp)
    # Validate references even when no diagnosis is available.
    assess_requirements(current, 'unknown', reviewed_evidence)
    diagnosis = inspection['diagnosis']
    hypotheses = []
    for hypothesis in diagnosis['hypotheses'] if diagnosis is not None else []:
        requirements = assess_requirements(current, hypothesis['mechanism'], reviewed_evidence)
        mechanics = assess_mechanics_consistency(
            hypothesis['mechanism'],
            inspection['evidence']['damage'],
            engineering_context=inspection['evidence']['engineering_context'],
            nde_measurements=inspection['nde_measurements'],
            structural_context=inspection['structural_context'],
        )
        hypotheses.append(dict(hypothesis=hypothesis, evidence_requirements=requirements,
                               mechanics_assessment=mechanics,
                               causal_verdict='not_established'))
    return dict(asset_id=inspection['asset_id'], region_id=inspection['region_id'],
                image_id=inspection['evidence']['image_id'], observed_at=inspection['observed_at'],
                diagnosis_available=diagnosis is not None, temporal_assessment=scenarios,
                hypotheses=hypotheses,
                limitation='Temporal scenarios are not mechanism tests. Generated claims and supplied references are not independently verified; expert review is required.')
