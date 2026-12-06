"""Physics- and mechanics-informed consistency checks (CPU-only, not causal proof)."""
import math

MECHANISM_ALIASES = {
    'shear': ('shear', 'diagonal tension', 'diagonal crack'),
    'flexure': ('flexure', 'flexural', 'bending'),
    'shrinkage': ('shrinkage', 'plastic shrinkage', 'drying shrinkage'),
    'corrosion': ('corrosion', 'rebar corrosion', 'rust', 'oxidation'),
    'fatigue': ('fatigue', 'cyclic'),
    'delamination': ('delamination', 'spalling', 'debonding'),
}


def normalize_mechanism(mechanism):
    """Map free-text mechanism descriptions to canonical keys or 'unknown'."""
    if not isinstance(mechanism, str) or not mechanism.strip():
        raise ValueError('Mechanism must be nonempty text')
    text = mechanism.strip().lower()
    if text in MECHANISM_ALIASES:
        return text
    for canonical, keywords in MECHANISM_ALIASES.items():
        if any(kw in text for kw in keywords):
            return canonical
    return 'unknown'


def axial_angle_diff(angle_a, angle_b):
    """Smallest angle between two axial orientations modulo 180 degrees."""
    diff = abs(angle_a - angle_b) % 180.0
    return min(diff, 180.0 - diff)


def stress_intensity_proxy(stress_range_mpa, crack_length_mm, geometry_factor=1.12):
    """Compute Mode-I LEFM stress-intensity proxy K_I = Y * d_sigma * sqrt(pi * a) in MPa*sqrt(m)."""
    for name, val in (('stress_range_mpa', stress_range_mpa),
                      ('crack_length_mm', crack_length_mm),
                      ('geometry_factor', geometry_factor)):
        if type(val) not in (int, float) or not math.isfinite(val) or val <= 0:
            raise ValueError(f'{name} must be a positive finite number')
    a_meters = crack_length_mm / 1000.0
    return geometry_factor * stress_range_mpa * math.sqrt(math.pi * a_meters)


def _check_orientation(canonical, damage, structural_context):
    angle = damage.get('dominant_orientation_deg')
    axis = (structural_context or {}).get('member_axis_deg')
    rebar_axis = (structural_context or {}).get('rebar_axis_deg', axis)
    if canonical == 'shrinkage':
        if angle is None:
            return {'status': 'consistent', 'detail': 'Isotropic/unoriented mask matches map/shrinkage pattern'}
        return {'status': 'insufficient_data', 'detail': 'Oriented crack does not rule out restrained shrinkage'}
    if angle is None:
        return {'status': 'insufficient_data', 'detail': 'Dominant pixel orientation is unavailable'}
    if axis is None and not (canonical == 'corrosion' and rebar_axis is not None):
        return {'status': 'insufficient_data', 'detail': 'Structural member_axis_deg is unavailable'}
    if canonical == 'flexure':
        diff = axial_angle_diff(angle, axis)
        ok = diff >= 65.0
        return {'status': 'consistent' if ok else 'conflicting',
                'angle_to_axis_deg': round(diff, 3),
                'detail': 'Perpendicular to tension axis (65-90 deg)' if ok else 'Not perpendicular to member axis'}
    if canonical == 'shear':
        diff = axial_angle_diff(angle, axis)
        ok = 25.0 <= diff <= 65.0
        return {'status': 'consistent' if ok else 'conflicting',
                'angle_to_axis_deg': round(diff, 3),
                'detail': 'Inclined diagonal orientation (25-65 deg)' if ok else 'Outside typical 25-65 deg shear band'}
    if canonical == 'corrosion':
        ref = rebar_axis if rebar_axis is not None else axis
        diff = axial_angle_diff(angle, ref)
        ok = diff <= 25.0
        return {'status': 'consistent' if ok else 'conflicting',
                'angle_to_rebar_deg': round(diff, 3),
                'detail': 'Aligned along reinforcement axis (<=25 deg)' if ok else 'Not aligned with reinforcement axis'}
    return {'status': 'insufficient_data', 'detail': 'No orientation rule for this mechanism'}


def _check_fracture(canonical, damage, engineering_context, structural_context):
    if canonical not in ('fatigue', 'flexure', 'shear'):
        return {'status': 'insufficient_data', 'detail': 'LEFM proxy not applicable'}
    scale = (engineering_context or {}).get('physical_scale_mm_per_pixel')
    bbox = damage.get('bounding_box')
    stress = (structural_context or {}).get('stress_range_mpa')
    threshold_k = (structural_context or {}).get('threshold_delta_k_mpa_sqrt_m')
    if scale is None or bbox is None or stress is None or threshold_k is None:
        return {'status': 'insufficient_data', 'detail': 'Requires physical scale, stress_range_mpa, and threshold_delta_k_mpa_sqrt_m'}
    y_factor = (structural_context or {}).get('geometry_factor', 1.12)
    crack_len_mm = math.hypot(bbox['width_px'] * scale, bbox['height_px'] * scale)
    delta_k = stress_intensity_proxy(stress, crack_len_mm, y_factor)
    ok = delta_k >= threshold_k
    return {'status': 'consistent' if ok else 'conflicting',
            'crack_length_mm': round(crack_len_mm, 4),
            'delta_k_mpa_sqrt_m': round(delta_k, 4),
            'threshold_delta_k_mpa_sqrt_m': threshold_k,
            'detail': 'Delta-K meets or exceeds propagation threshold' if ok else 'Delta-K below propagation threshold'}


def _check_nde(canonical, nde):
    if not nde:
        return {'status': 'insufficient_data', 'detail': 'No NDE measurements supplied'}
    if canonical == 'corrosion' and 'half_cell_potential_mv' in nde:
        mv = nde['half_cell_potential_mv']
        if mv <= -350:
            return {'status': 'consistent', 'detail': f'Half-cell potential {mv} mV <= -350 mV indicates high corrosion activity'}
        if mv >= -200:
            return {'status': 'conflicting', 'detail': f'Half-cell potential {mv} mV >= -200 mV indicates low corrosion probability'}
        return {'status': 'insufficient_data', 'detail': f'Half-cell potential {mv} mV is in uncertain transition band'}
    if canonical == 'delamination':
        if 'delamination_detected' in nde:
            detected = bool(nde['delamination_detected'])
            return {'status': 'consistent' if detected else 'conflicting',
                    'detail': 'NDE delamination flag matches' if detected else 'NDE found no delamination'}
        if 'ultrasonic_pulse_velocity_mps' in nde:
            upv = nde['ultrasonic_pulse_velocity_mps']
            return {'status': 'consistent' if upv < 3000 else 'conflicting',
                    'detail': f'UPV {upv} m/s (<3000 suggests internal void/delamination)'}
    return {'status': 'insufficient_data', 'detail': 'No mechanism-specific NDE threshold matched'}


def assess_mechanics_consistency(mechanism, damage, engineering_context=None,
                                 nde_measurements=None, structural_context=None):
    """Evaluate orientation, LEFM stress-intensity, and NDE consistency."""
    canonical = normalize_mechanism(mechanism)
    orientation = _check_orientation(canonical, damage, structural_context)
    fracture = _check_fracture(canonical, damage, engineering_context, structural_context)
    nde = _check_nde(canonical, nde_measurements)
    statuses = [c['status'] for c in (orientation, fracture, nde) if c['status'] != 'insufficient_data']
    if not statuses:
        overall = 'insufficient_data'
    elif 'conflicting' in statuses:
        overall = 'conflicting'
    else:
        overall = 'consistent'
    return {
        'canonical_mechanism': canonical,
        'orientation_check': orientation,
        'fracture_check': fracture,
        'nde_check': nde,
        'overall_consistency': overall,
        'checks_run': len(statuses),
        'limitation': 'Simplified 2-D mechanics and NDE heuristics; not a finite-element model or causal proof.',
    }
