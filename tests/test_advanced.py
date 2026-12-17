import unittest
from medex_engineering.advanced import dispatch
class AdvancedTests(unittest.TestCase):
    def runop(self,n,**kw):
        r=dispatch(n,kw); self.assertTrue(r['success'],r); return r['result']
    def test_linear(self):
        r=self.runop('linear',matrix=[[2,1],[1,-1]],rhs=[5,1]); self.assertAlmostEqual(r['solution'][0],2); self.assertAlmostEqual(r['solution'][1],1)
    def test_singular(self):
        self.assertFalse(dispatch('linear',dict(matrix=[[1,1],[2,2]],rhs=[1,2]))['success'])
    def test_integral(self): self.assertEqual(self.runop('integrate',samples=[0,1,2],step=1)['integral'],2)
    def test_decay(self): self.assertLess(self.runop('decay',initial=1,rate=1,dt=.01,steps=100)['absolute_error'],.003)
    def test_unstable(self): self.assertFalse(dispatch('decay',dict(initial=1,rate=2,dt=1,steps=2))['success'])
    def test_section(self): self.assertEqual(self.runop('section',width=2,height=3)['Ix'],4.5)
    def test_csv(self): self.assertEqual(self.runop('inspect_data',text='a,b\n1\n2,3',format='csv')['ragged_rows'],1)
    def test_json(self): self.assertEqual(self.runop('inspect_data',text='{"a":1}',format='json')['keys'],['a'])
    def test_optimize(self):
        r=self.runop('optimize',options=[dict(cost=1,checks=[dict(value=4,maximum=3)]),dict(cost=2,checks=[dict(value=2,maximum=3)])]); self.assertEqual(r['best']['cost'],2)
    def test_proof(self): self.assertEqual(self.runop('proof',expression='24/8',claimed=.33)['status'],'FAIL')
