import unittest
from control_research import TF,nyquist_research

class NyquistResearchTests(unittest.TestCase):
    def check_case(self,g,k,p,z,w):
        r=nyquist_research(g,TF([k],[1]))
        self.assertEqual(r['status'],'consistent',r)
        self.assertEqual((r['open_rhp'],r['closed_rhp'],r['winding']),(p,z,w))
    def test_stable(self):
        self.check_case(TF([1],[1,1]),2,0,0,0)
    def test_stabilized_unstable_plant(self):
        self.check_case(TF([1],[1,-1]),2,1,0,-1)
    def test_unstable_closed_loop(self):
        self.check_case(TF([-2],[1,1]),1,0,1,1)
    def test_open_and_closed_unstable(self):
        self.check_case(TF([1],[1,-1]),.5,1,1,0)
    def test_integrator_indeterminate(self):
        r=nyquist_research(TF([1],[1,0]),TF([1],[1]))
        self.assertEqual(r['status'],'indeterminate');self.assertIsNone(r['winding'])
    def test_closed_axis_indeterminate(self):
        self.assertEqual(nyquist_research(TF([1],[1,-1]),TF([1],[1]))['status'],'indeterminate')
    def test_constant_loop(self):
        self.check_case(TF([2],[1]),3,0,0,0)
