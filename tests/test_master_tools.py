import unittest
from medex_engineering.master_tools import dispatch
class MasterTests(unittest.TestCase):
    def test_operations(self):
        cases=[('knowledge',{'topic':'ohm'}),('simulation',{'initial':0,'rate':2,'dt':1,'steps':3}),('model_bridge',{'model':'test'}),('benchmark',{'cases':[{'expression':'2+2','expected':4}]}),('project_files',{'paths':['a.csv']}),('cad_geometry',{'length':2,'width':3,'height':4}),('standards',{'requirements':[]}),('safety',{'checks':[{'value':2,'maximum':3}]}),('strategies',{'expressions':['2+2','2*2']}),('critical_review',{'items':[]}),('cost',{'options':[{'feasible':True,'cost':5}]}),('report',{'title':'Test','findings':['OK']}),('planner',{'tasks':[{'id':'a'},{'id':'b','depends':['a']}]}),('resources',{'seconds':100,'weights':{'a':1,'b':1}})]
        for name,args in cases:
            with self.subTest(name=name): self.assertTrue(dispatch(name,args)['success'])
    def test_values(self):
        self.assertEqual(dispatch('cad_geometry',dict(length=2,width=3,height=4))['result']['volume'],24)
        self.assertEqual(dispatch('simulation',dict(initial=0,rate=2,dt=1,steps=3))['result']['final'],6)
        self.assertFalse(dispatch('planner',{'tasks':[{'id':'a','depends':['a']}]})['success'])
        self.assertEqual(dispatch('safety',{'checks':[]})['result']['status'],'UNCONFIRMED')
