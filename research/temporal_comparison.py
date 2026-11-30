"""Compare observed mask measurements, not physical deterioration."""
from datetime import datetime
from .structural_evidence import validate_inspection


def compare_inspections(previous, current):
    a, b = map(validate_inspection, (previous, current))
    if (a['asset_id'], a['region_id']) != (b['asset_id'], b['region_id']):
        raise ValueError('Inspections must describe the same asset and region')
    elapsed = (datetime.fromisoformat(b['observed_at']) - datetime.fromisoformat(a['observed_at'])).total_seconds() / 86400
    if elapsed <= 0:
        raise ValueError('Current inspection must follow previous inspection')
    x, y = a['evidence']['damage'], b['evidence']['damage']
    reasons = []
    for key in ('mask_width_px', 'mask_height_px', 'threshold'):
        if x[key] != y[key]:
            reasons.append(f'Mismatched {key}')
    # These identifiers are explicit user assertions, not automated registration.
    for key in ('view_id', 'protocol_id', 'model_id'):
        u, v = (a['imaging_context'] or {}).get(key), (b['imaging_context'] or {}).get(key)
        if not isinstance(u, str) or not u.strip() or u != v:
            reasons.append(f'Missing or mismatched {key}')
    result = dict(asset_id=a['asset_id'], region_id=a['region_id'], elapsed_days=elapsed,
                  comparable=not reasons, limitations=reasons, changes=None,
                  interpretation='Observed mask differences only; physical progression is unverified.')
    if not reasons:
        p, q = x['dominant_orientation_deg'], y['dominant_orientation_deg']
        result['changes'] = dict(coverage_percentage_points=y['crack_area_percent']-x['crack_area_percent'],
                                 crack_pixels=y['crack_pixels']-x['crack_pixels'],
                                 connected_regions=y['connected_regions_8']-x['connected_regions_8'],
                                 orientation_difference_deg=None if p is None or q is None else min(abs(p-q),180-abs(p-q)))
    return result
