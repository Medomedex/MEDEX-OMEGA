"""Offline specialist review and reproducible calculation records."""
import hashlib
import json
from .result_verification import verify_result, verify_constraint

ROLES = {
    'electrical': 'Check circuit topology, electrical units, power balance and component limits.',
    'mechanical': 'Check loads, boundary conditions, stress, deformation and material assumptions.',
    'civil': 'Check load paths, geometry, support conditions and supplied design requirements.',
    'safety': 'Check all supplied hard constraints; mark missing evidence UNKNOWN.',
}

def canonical(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(',', ':'))

def proof(expression, claimed, claimed_unit, expected_unit):
    result = verify_result(claimed, expression, claimed_unit, expected_unit)
    record = {'calculation': result, 'scope': 'Numerical agreement only; equation and inputs require independent validation.'}
    return {'record': record, 'sha256': hashlib.sha256(canonical(record).encode()).hexdigest()}

def check_record(record, sha256):
    return hashlib.sha256(canonical(record).encode()).hexdigest() == sha256

def council_policy(role):
    return ROLES[role] + ' Use only supplied task resources. Do not invent evidence or modify files. Return specific findings, not certification.'

def dispatch(operation, arguments):
    try:
        functions = {'proof': proof, 'check_record': check_record, 'constraint': verify_constraint}
        if operation not in functions or not isinstance(arguments, dict):
            raise ValueError('Invalid operation')
        return {'success': True, 'result': functions[operation](**arguments)}
    except (ValueError, TypeError, KeyError, ArithmeticError, RecursionError) as exc:
        return {'success': False, 'error': str(exc)}
