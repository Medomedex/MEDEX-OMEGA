"""Bounded advisory specialist orchestration; not engineering certification."""
import asyncio
import json
from .smart_council import select_roles
from .council import council_policy
from .verification_protocol import parse_review

ROLES = ('safety', 'electrical', 'mechanical', 'civil')

async def review_council(session, agent, conversation, verifier, tools, task, plan, summary, reserve):
    findings = []
    for role in select_roles(task):
        left = session.time_left()
        if left is None or left < reserve + 120:
            findings.append({'role': role, 'status': 'SKIPPED_TIME'})
            continue
        budget = min(90, (left-reserve)/4)
        prompt = json.dumps({'task': task, 'plan': plan, 'summary': summary}, ensure_ascii=False)
        try:
            text = await asyncio.wait_for(agent(session, conversation(verifier+'\n\n'+council_policy(role)+' If outside your specialty, report applicability limitations.', session, prompt), tools, left-budget), timeout=budget)
            findings.append({'role': role, 'checks': parse_review(text)})
        except asyncio.TimeoutError:
            findings.append({'role': role, 'status': 'TIMEOUT'})
    return json.dumps(findings, ensure_ascii=False, allow_nan=False)

async def guarded_dispatch(session, fn, tools, dispatch):
    allowed = {t['function']['name'] for t in tools}
    if fn.get('name') not in allowed:
        fn['arguments'] = '{}'
        return 'error: tool not allowed for this role'
    return await dispatch(session, fn)
