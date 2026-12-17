import unittest
from medex_engineering.council import proof, check_record, council_policy, dispatch

class CouncilTests(unittest.TestCase):
    def test_correct(self):
        self.assertTrue(proof('24/8',3,'A','A')['record']['calculation']['verified'])
    def test_wrong(self):
        self.assertFalse(proof('24/8',.33,'A','A')['record']['calculation']['verified'])
    def test_hash(self):
        p=proof('24/8',3,'A','A')
        self.assertTrue(check_record(**p))
    def test_tamper(self):
        p=proof('24/8',3,'A','A'); p['record']['scope']='changed'
        self.assertFalse(check_record(**p))
    def test_roles(self):
        for role in ('electrical','mechanical','civil','safety'):
            self.assertIn('Do not invent',council_policy(role))
    def test_invalid_operation(self):
        self.assertFalse(dispatch('invalid',{})['success'])
    def test_constraint(self):
        self.assertFalse(dispatch('constraint',{'value':10,'maximum':5})['result']['verified'])
