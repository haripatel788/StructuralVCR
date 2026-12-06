"""Reviewable evidence requirements; no automatic causal diagnosis."""
from .structural_evidence import validate_inspection

RULES = {
    'shear': ('member_geometry', 'load_history', 'reinforcement_details', 'crack_mapping'),
    'flexure': ('member_geometry', 'load_history', 'reinforcement_details', 'crack_mapping'),
    'shrinkage': ('material_history', 'curing_conditions', 'restraint_conditions', 'crack_mapping'),
    'corrosion': ('exposure_history', 'reinforcement_details', 'corrosion_inspection', 'crack_mapping'),
    'fatigue': ('load_history', 'stress_cycles', 'material_toughness', 'crack_mapping'),
    'delamination': ('nde_inspection', 'exposure_history', 'member_geometry', 'crack_mapping'),
}


def assess_requirements(record, mechanism, reviewed_evidence=None):
    """Inventory researcher-reviewed evidence references, not their truth or direction."""
    inspection = validate_inspection(record)
    if not isinstance(mechanism, str) or not mechanism.strip():
        raise ValueError('Mechanism must be nonempty text')
    mechanism = mechanism.strip().lower()
    if reviewed_evidence is None:
        reviewed_evidence = {}
    if not isinstance(reviewed_evidence, dict) or any(
        not isinstance(k, str) or not k.strip() or not isinstance(v, str) or not v.strip()
        for k, v in reviewed_evidence.items()):
        raise ValueError('Expected evidence names mapped to nonempty review references')
    required = RULES.get(mechanism)
    present = [] if required is None else [k for k in required if k in reviewed_evidence]
    missing = [] if required is None else [k for k in required if k not in reviewed_evidence]
    status = ('unknown_mechanism' if required is None else
              'insufficient_evidence' if missing else 'ready_for_expert_review')
    return dict(mechanism=mechanism, image_id=inspection['evidence']['image_id'],
                status=status, required_evidence=list(required or ()),
                missing_evidence=missing, reviewed_references={k: reviewed_evidence[k] for k in present},
                limitation='Illustrative requirements, not validated engineering rules. References are researcher assertions; no causal or safety conclusion is established.')
