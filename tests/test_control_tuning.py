import unittest
import numpy as np
from control_research import TF,filtered_pid,feedback
from control_tuning import imc_pi,pole_placement_pi,compare_tuning

class TuningTests(unittest.TestCase):
    def test_imc_formula(self):
        np.testing.assert_allclose(imc_pi(2,3,1.5),(1,1/3,0))
    def test_imc_exact_response(self):
        t,rows,curves=compare_tuning(2,3,1.5,.8,(1,.5,0),.05)
        y,u=curves['IMC PI']
        np.testing.assert_allclose(y,1-np.exp(-t/1.5),atol=2e-11)
        np.testing.assert_allclose(u,.5+(1-.5)*np.exp(-t/1.5),atol=2e-11)
    def test_pole_match(self):
        K,T,w,zeta=2,3,.8,.7
        gains=pole_placement_pi(K,T,w,zeta)
        m=feedback(TF([K],[T,1]),filtered_pid(*gains,.05))
        np.testing.assert_allclose(np.sort_complex(m.poles),np.sort_complex(np.roots([1,2*zeta*w,w*w])),atol=1e-12)
    def test_negative_proportional_gain_rejected(self):
        with self.assertRaises(ValueError):pole_placement_pi(1,1,.5,.5)
        _,rows,curves=compare_tuning(1,1,2,.5,(1,1,0),.05)
        self.assertEqual(rows[2]['status'],'requires negative Kp')
        self.assertNotIn('Pole placement PI',curves)
    def test_identical_grid_and_metrics(self):
        t,rows,curves=compare_tuning(1,1,.8,1,(1,1,.1),.05)
        self.assertEqual(len(t),2001);self.assertEqual(len(curves),3)
        for r in rows:
            y,u=curves[r['method']]
            self.assertEqual(y.shape,t.shape);self.assertEqual(u.shape,t.shape)
            self.assertAlmostEqual(r['IAE'],np.sum((np.abs(1-y[:-1])+np.abs(1-y[1:]))*np.diff(t)/2))
            self.assertAlmostEqual(r['peak_abs_u'],max(abs(u)))
    def test_manual_p_only_error(self):
        t,rows,curves=compare_tuning(1,1,1,1,(1,0,0),.05)
        self.assertAlmostEqual(rows[0]['final_error'],.5,places=8)
    def test_bad_parameters(self):
        for args in [(0,1,1,1),(1,1,0,1),(1,1,3,1),(1,1,1,np.nan)]:
            with self.assertRaises(ValueError):compare_tuning(*args,(1,1,0),.05)
    def test_bad_manual_does_not_hide_valid_methods(self):
        _,rows,curves=compare_tuning(1,1,1,1,(-1,0,0),.05)
        self.assertEqual(rows[0]['status'],'unavailable')
        self.assertIn('IMC PI',curves)
