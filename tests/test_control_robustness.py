import unittest
import numpy as np
from control_research import TF,filtered_pid
from control_robustness import scaled_plant,robustness_grid

class RobustnessTests(unittest.TestCase):
    def test_scaled_transfer_function(self):
        p=TF([2,3],[1,4,5]);s=1j*np.logspace(-2,2,41)
        np.testing.assert_allclose(scaled_plant(p,1.3,.7).evaluate(s),1.3*p.evaluate(.7*s),rtol=1e-12)
    def test_independent_uncertainty_analytic_poles(self):
        _,rows,_,_=robustness_grid(TF([1],[1,-1]),TF([2],[1]),80,20,3,5)
        self.assertEqual(len(rows),9)
        for r in rows:
            expected=(1-2*r['gain_factor'])/r['time_factor']
            self.assertAlmostEqual(r['rightmost_real'],expected)
            self.assertEqual(r['classification'],'stable' if expected<0 else 'unstable')
    def test_zero_uncertainty_exact_step(self):
        t,rows,envelope,nominal=robustness_grid(TF([1],[1,1]),TF([2],[1]),0,0,5,4)
        self.assertEqual(len(rows),1)
        expected=2/3*(1-np.exp(-3*t))
        np.testing.assert_allclose(nominal,expected,atol=1e-12)
        np.testing.assert_allclose(envelope[0],expected,atol=1e-12)
        np.testing.assert_allclose(envelope[1],expected,atol=1e-12)
        self.assertAlmostEqual(rows[0]['peak_sampled_S'],abs((1+1000j)/(3+1000j)))
        self.assertAlmostEqual(rows[0]['peak_abs_u'],2)
    def test_unstable_excluded(self):
        _,rows,envelope,nominal=robustness_grid(TF([1],[1,-1]),TF([.2],[1]),10,10,3,4)
        self.assertTrue(all(r['classification']=='unstable' for r in rows))
        self.assertTrue(all(r['peak_sampled_S'] is None for r in rows))
        self.assertIsNone(envelope);self.assertIsNone(nominal)
    def test_envelope_contains_nominal(self):
        _,rows,envelope,nominal=robustness_grid(TF([2],[1,1]),filtered_pid(1,1,.1,.05),20,30,3,10)
        self.assertEqual(len(rows),9);self.assertTrue(all(r['metrics']=='sampled' for r in rows))
        self.assertTrue(np.all(envelope[0]<=nominal));self.assertTrue(np.all(nominal<=envelope[1]))
    def test_axis_and_singular_separate(self):
        _,rows,_,_=robustness_grid(TF([1],[1,-1]),TF([1],[1]),0,0)
        self.assertEqual(rows[0]['classification'],'near-axis / indeterminate')
        _,rows,_,_=robustness_grid(TF([-1],[1]),TF([1],[1]),0,0)
        self.assertEqual(rows[0]['classification'],'unavailable')
    def test_static_model_has_no_pole(self):
        _,rows,_,_=robustness_grid(TF([2],[1]),TF([3],[1]),0,0)
        self.assertIsNone(rows[0]['rightmost_real'])
        self.assertEqual(rows[0]['metrics'],'sampled')
    def test_validation(self):
        p,c=TF([1],[1,1]),TF([1],[1])
        for args in [(-1,0,3,2),(0,81,3,2),(0,0,4,2),(0,0,3,np.nan),(0,0,3,201)]:
            with self.assertRaises(ValueError):robustness_grid(p,c,*args)
        with self.assertRaises(ValueError):scaled_plant(p,0,1)
