import unittest
import numpy as np
from control_research import TF, filtered_pid, root_locus_research, feedback

class RootLocusResearchTests(unittest.TestCase):
    def test_first_order_analytic(self):
        k,p,s=root_locus_research(TF([1],[1,-1]),TF([1],[1]),[0,.5,1,2])
        np.testing.assert_allclose(p[:,0],1-k)
        self.assertEqual(s,['unstable','unstable','near-axis / indeterminate','stable'])
    def test_second_order_branch_sets(self):
        k,p,_=root_locus_research(TF([1],[1,2,0]),TF([1],[1]),[0,.5,1,2,4])
        for i,gain in enumerate(k):
            expected=np.array([-1+np.sqrt(complex(1-gain)),-1-np.sqrt(complex(1-gain))])
            np.testing.assert_allclose(np.sort_complex(p[i]),np.sort_complex(expected),atol=1e-7)
    def test_characteristic_residual(self):
        g=TF([1,2],[1,4,5]);c=filtered_pid(2,1,0.5,.2)
        k,p,_=root_locus_research(g,c,np.linspace(0,5,41))
        for i,gain in enumerate(k):
            characteristic=np.polyadd(np.polymul(g.den,c.den),gain*np.polymul(g.num,c.num))
            scale=np.polyval(abs(characteristic),abs(p[i]))
            self.assertLess(np.max(abs(np.polyval(characteristic,p[i]))/np.maximum(scale,1e-14)),1e-8)
    def test_singular_gap(self):
        k,p,s=root_locus_research(TF([-1,-2],[1,1]),TF([1],[1]),[0,.5,1,1.5,2])
        self.assertEqual(s[2],'unavailable');self.assertTrue(np.isnan(p[2]).all())
        self.assertTrue(np.isfinite(p[[0,1,3,4]]).all())
    def test_constant_system(self):
        k,p,s=root_locus_research(TF([1],[1]),TF([2],[1]),[0,1])
        self.assertEqual(p.shape,(2,0));self.assertEqual(s,['stable','stable'])
    def test_unreduced_mode_retained(self):
        k,p,s=root_locus_research(TF([1,-1],[1,-1]),TF([1],[1]),[0,1,2])
        np.testing.assert_allclose(p[:,0],1);self.assertEqual(s,['unstable']*3)
    def test_invalid_factors(self):
        for k in [[],[-1],[1,1],[2,1],[np.nan],np.arange(1001)]:
            with self.assertRaises(ValueError):
                root_locus_research(TF([1],[1,1]),TF([1],[1]),k)
