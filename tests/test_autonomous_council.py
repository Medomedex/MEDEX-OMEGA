import json
import unittest
from medex_engineering.autonomous_council import review_council, guarded_dispatch

class Session:
    def __init__(self, left=3600): self.left=left
    def time_left(self): return self.left

class CouncilTests(unittest.IsolatedAsyncioTestCase):
    async def test_roles(self):
        calls=[]
        async def agent(*args):
            calls.append(args)
            return '{"checks":[{"name":"x","status":"PASS","critical":true,"evidence":"example"}]}'
        result=json.loads(await review_council(Session(),agent,lambda *a:a,'review',[], 'task','plan','summary',300))
        self.assertEqual(len(calls),4)
        self.assertEqual(len(result),4)
        self.assertTrue(all(x['checks'][0]['status']=='PASS' for x in result))
    async def test_time(self):
        async def agent(*args): self.fail('unexpected call')
        result=json.loads(await review_council(Session(100),agent,lambda *a:a,'review',[],'t','p','s',300))
        self.assertTrue(all(x['status']=='SKIPPED_TIME' for x in result))
    async def test_denied(self):
        async def dispatch(*args): self.fail('unauthorized dispatch')
        for name in ('bash','write_file','python_execute','unknown'):
            result=await guarded_dispatch(None,{'name':name,'arguments':'{}'},[],dispatch)
            self.assertIn('not allowed',result)
    async def test_allowed(self):
        async def dispatch(*args): return 'ok'
        self.assertEqual(await guarded_dispatch(None,{'name':'read_file'},[{'function':{'name':'read_file'}}],dispatch),'ok')
