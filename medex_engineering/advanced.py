"""Bounded offline engineering utilities, not certified design software."""
import math
import json
import csv
import io
from itertools import product
from .math_engine import evaluate


def num(x):
    if type(x) not in (int,float) or not math.isfinite(x) or abs(x)>1e50:
        raise ValueError('Invalid numeric input')
    return float(x)


def linear(matrix, rhs):
    n=len(rhs)
    if not 1<=n<=20 or len(matrix)!=n or any(len(r)!=n for r in matrix):
        raise ValueError('Invalid matrix dimensions')
    a=[[num(v) for v in r]+[num(b)] for r,b in zip(matrix,rhs)]
    for i in range(n):
        k=max(range(i,n),key=lambda k:abs(a[k][i]))
        a[i],a[k]=a[k],a[i]
        p=a[i][i]
        if abs(p)<1e-14: raise ValueError('Singular or poorly scaled matrix')
        a[i]=[v/p for v in a[i]]
        for j in range(n):
            if j!=i:
                f=a[j][i]; a[j]=[v-f*w for v,w in zip(a[j],a[i])]
    x=[r[-1] for r in a]
    residual=max(abs(math.fsum(v*w for v,w in zip(r,x))-b) for r,b in zip(matrix,rhs))
    return {'solution':x,'max_absolute_residual':residual}


def integrate(samples, step):
    h=num(step)
    if h<=0 or not 2<=len(samples)<=10000: raise ValueError('Invalid samples')
    y=list(map(num,samples))
    return {'integral':h*math.fsum((a+b)/2 for a,b in zip(y,y[1:])), 'method':'trapezoidal'}


def decay(initial, rate, dt, steps):
    y,k,h=map(num,(initial,rate,dt))
    if k<0 or h<=0 or type(steps) is not int or not 1<=steps<=10000: raise ValueError('Invalid simulation')
    exact=y*math.exp(-k*h*steps)
    if k*h>1: raise ValueError('Euler step too large for monotonic decay')
    approx=y*(1-k*h)**steps
    return {'euler':approx,'analytic':exact,'absolute_error':abs(approx-exact)}


def section(width,height):
    b,h=map(num,(width,height))
    if min(b,h)<=0: raise ValueError('Positive dimensions required')
    return {'area':b*h,'Ix':b*h**3/12,'Iy':h*b**3/12,'scope':'solid rectangle, consistent length units'}


def inspect_data(text, format):
    if not isinstance(text,str) or len(text)>100000: raise ValueError('Invalid data size')
    if format=='csv':
        rows=list(csv.reader(io.StringIO(text)))
        if not rows: raise ValueError('Empty CSV')
        return {'columns':rows[0],'rows':len(rows)-1,'ragged_rows':sum(len(r)!=len(rows[0]) for r in rows[1:])}
    if format=='json':
        obj=json.loads(text)
        return {'type':type(obj).__name__,'items':len(obj) if isinstance(obj,(list,dict)) else None,'keys':list(obj)[:100] if isinstance(obj,dict) else []}
    raise ValueError('Unsupported format')


def optimize(options):
    if not 1<=len(options)<=1000: raise ValueError('Invalid options')
    feasible=[]
    for o in options:
        cost=num(o['cost']); checks=o['checks']
        if cost<0 or not checks: continue
        if all(num(c['value'])<=num(c['maximum']) for c in checks): feasible.append((cost,o))
    return {'best':min(feasible,key=lambda p:p[0])[1] if feasible else None,'scope':'enumerated options and supplied upper bounds only'}


def proof(expression, claimed, tolerance=1e-8):
    expected=evaluate(expression); claimed=num(claimed); tol=num(tolerance)
    if not 0<=tol<=1e-3: raise ValueError('Invalid tolerance')
    return {'expression':expression,'claimed':claimed,'computed':expected,'absolute_error':abs(expected-claimed),'status':'PASS' if math.isclose(expected,claimed,rel_tol=tol,abs_tol=tol) else 'FAIL','scope':'numerical agreement only'}

OPS={f.__name__:f for f in (linear,integrate,decay,section,inspect_data,optimize,proof)}
def dispatch(operation,arguments):
    try:
        if not isinstance(arguments,dict): raise ValueError('Expected object')
        result=OPS[operation](**arguments)
        json.dumps(result,allow_nan=False)
        return {'success':True,'result':result}
    except (ValueError,TypeError,KeyError,ArithmeticError,RecursionError) as e:
        return {'success':False,'error':str(e)}
