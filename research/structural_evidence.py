"""Validate matched inspection records using upstream research schemas."""
from copy import deepcopy
from datetime import datetime, timezone
from .damage_schema import validate_report
from .response_schema import parse_response


def validate_inspection(record):
    if not isinstance(record, dict):
        raise ValueError('Expected inspection object')
    for key in ('asset_id', 'region_id', 'observed_at'):
        if not isinstance(record.get(key), str) or not record[key].strip():
            raise ValueError(f'Missing {key}')
    try:
        timestamp = datetime.fromisoformat(record['observed_at'].replace('Z', '+00:00'))
        if timestamp.utcoffset() is None:
            raise ValueError('Timezone required')
    except ValueError as exc:
        raise ValueError('Expected timezone-aware inspection timestamp') from exc
    evidence = validate_report(record.get('damage_report'))
    imaging = record.get('imaging_context')
    if imaging is not None and not isinstance(imaging, dict):
        raise ValueError('Expected imaging context object or null')
    structural = record.get('structural_context')
    if structural is not None and not isinstance(structural, dict):
        raise ValueError('Expected structural context object or null')
    nde = record.get('damage_report', {}).get('nde_measurements') if isinstance(record.get('damage_report'), dict) else None
    if nde is not None and not isinstance(nde, dict):
        raise ValueError('Expected nde_measurements object or null')
    diagnosis = record.get('diagnosis')
    response = None
    if diagnosis is not None:
        if not isinstance(diagnosis, dict) or diagnosis.get('image_id') != evidence['image_id']:
            raise ValueError('Diagnosis image identity mismatch')
        if diagnosis.get('schema_valid') is not True or diagnosis.get('runtime_error'):
            raise ValueError('Diagnosis must have a valid generated response')
        response = parse_response(diagnosis.get('raw_response'))
        if response != diagnosis.get('response'):
            raise ValueError('Parsed diagnosis mismatch')
    return deepcopy(dict(asset_id=record['asset_id'], region_id=record['region_id'],
                         observed_at=timestamp.astimezone(timezone.utc).isoformat(),
                         evidence=evidence, imaging_context=imaging,
                         structural_context=structural, nde_measurements=nde,
                         diagnosis=response))
