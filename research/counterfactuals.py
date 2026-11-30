"""Illustrative measurement scenarios, not causal interventions."""
from math import isfinite
from .temporal_comparison import compare_inspections


def build_scenarios(previous, current, tolerance_pp):
    """Compare observed coverage change with mutually exclusive scenario bands.

    Tolerance is supplied by the researcher, in percentage points.
    """
    if type(tolerance_pp) not in (int, float) or not isfinite(tolerance_pp) or not 0 <= tolerance_pp < 100:
        raise ValueError('Expected finite tolerance in [0, 100) percentage points')
    comparison = compare_inspections(previous, current)
    delta = comparison['changes']['coverage_percentage_points'] if comparison['comparable'] else None
    bands = [('stable', 'absolute change <= tolerance'),
             ('increasing', 'change > tolerance'),
             ('decreasing', 'change < negative tolerance')]
    matches = None if delta is None else (abs(delta) <= tolerance_pp, delta > tolerance_pp, delta < -tolerance_pp)
    return dict(comparison=comparison, tolerance_pp=tolerance_pp,
                scenarios=[dict(name=name, expectation=expectation,
                                status='insufficient_evidence' if matches is None else
                                ('consistent' if matches[i] else 'conflicting'))
                           for i, (name, expectation) in enumerate(bands)],
                limitation='Measurement scenarios only; no causal intervention or physical prognosis is established.')
