"""Initial offline engineering utilities; not certified engineering software."""
import math
import json
from pathlib import PurePosixPath
from .result_verification import verify_constraint
from .math_engine import evaluate

KNOWLEDGE = {'ohm': 'I = V/R for an ohmic resistor', 'stress': 'Axial nominal stress = F/A', 'power': 'DC electrical power = V*I'}

def knowledge(topic):
    return {'definition': KNOWLEDGE.get(topic), 'known': topic in KNOWLEDGE}

def simulation(initial, rate, dt, steps):
    if type(steps) is not int or not 1 <= steps <= 1000 or not 0 < dt <= 1e6:
        raise ValueError('Invalid simulation parameters')
    values = [float(initial)]
    for _ in range(steps):
        value = values[-1] + rate * dt
        if not math.isfinite(value): raise ValueError('Nonfinite simulation')
        values.append(value)
    return {'method': 'constant-rate Euler', 'final': values[-1], 'steps': steps}

def model_bridge(model):
    return {'declared_model': model, 'note': 'Metadata only; existing PLE client handles model calls'}

def benchmark(cases):
    if not 1 <= len(cases) <= 100: raise ValueError('Invalid case count')
    return [{'expression': c['expression'], 'pass': math.isclose(evaluate(c['expression']), c['expected'], rel_tol=1e-8, abs_tol=1e-10)} for c in cases]

def project_files(paths):
    if len(paths)>1000: raise ValueError('Too many paths')
    return [{'path': p, 'extension': PurePosixPath(p).suffix.lower()} for p in paths]

def cad_geometry(length, width, height):
    if not all(math.isfinite(x) and x>0 for x in (length,width,height)): raise ValueError('Invalid dimensions')
    return {'volume': length*width*height, 'surface_area': 2*(length*width+width*height+length*height), 'scope':'rectangular solid only'}

def standards(requirements):
    return {'requirements': requirements, 'status':'UNVERIFIED', 'note':'Check supplied authoritative standard and edition'}

def safety(checks):
    results=[verify_constraint(**c) for c in checks]
    return {'status':'PASS' if results and all(r['verified'] for r in results) else 'UNCONFIRMED', 'checks':results, 'scope':'numeric bounds only'}

def strategies(expressions):
    if not 2 <= len(expressions) <= 10: raise ValueError('Need 2-10 expressions')
    values=[evaluate(e) for e in expressions]
    return {'values':values,'agreement':all(math.isclose(v,values[0],rel_tol=1e-8,abs_tol=1e-10) for v in values)}

def critical_review(items):
    return {'unresolved':[i for i in items if i.get('status')!='PASS' or not i.get('evidence')], 'scope':'reported evidence only'}

def cost(options):
    feasible=[o for o in options if o.get('feasible') is True and math.isfinite(o['cost']) and o['cost']>=0]
    return {'best':min(feasible,key=lambda o:o['cost']) if feasible else None}

def report(title, findings):
    return '# '+title+'\n\n'+ '\n'.join('- '+str(f) for f in findings)

def planner(tasks):
    pending={t['id']:set(t.get('depends',[])) for t in tasks}
    if len(pending)!=len(tasks): raise ValueError('Duplicate task')
    order=[]
    while pending:
        ready=sorted(k for k,v in pending.items() if not v)
        if not ready: raise ValueError('Cycle or missing dependency')
        for k in ready: del pending[k]
        order.extend(ready)
        for v in pending.values(): v.difference_update(ready)
    return order

def resources(seconds, weights):
    if not math.isfinite(seconds) or seconds<0 or not weights or any(not math.isfinite(w) or w<=0 for w in weights.values()): raise ValueError('Invalid budget')
    return {k:seconds*v/sum(weights.values()) for k,v in weights.items()}

TOOLS={f.__name__:f for f in (knowledge,simulation,model_bridge,benchmark,project_files,cad_geometry,standards,safety,strategies,critical_review,cost,report,planner,resources)}

def dispatch(operation, arguments):
    try:
        if operation not in TOOLS or not isinstance(arguments,dict): raise ValueError('Invalid operation')
        result=TOOLS[operation](**arguments)
        json.dumps(result,allow_nan=False)
        return {'success':True,'result':result}
    except (ValueError,TypeError,KeyError,ArithmeticError,AttributeError) as exc:
        return {'success':False,'error':str(exc)}
