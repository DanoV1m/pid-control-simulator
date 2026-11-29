import unittest
import numpy as np
from scipy import signal
from control_research import TF, filtered_pid, feedback, sampled_sensitivity

class ResearchTests(unittest.TestCase):
    def test_input_contract(self):
        for n,d in [([1,2],[1]),([1],[0]),([np.nan],[1]),([[1]],[1]),([1j],[1]),([1],[1]*14)]:
            with self.subTest(n=n,d=d), self.assertRaises(ValueError): TF(n,d)
    def test_normalization_and_zero(self):
        m=TF([0,2],[2,4]); np.testing.assert_allclose(m.num,[1]); np.testing.assert_allclose(m.den,[1,2]); self.assertEqual(TF([0,0],[1]).num[0],0)
    def test_immutable_coefficients(self):
        m=TF([1],[1,2]); self.assertFalse(m.num.flags.writeable); self.assertFalse(m.den.flags.writeable)
    def test_filtered_pid_matches_direct_expression(self):
        s=1j*np.logspace(-3,3,61)
        for kp,ki,kd in [(2,0,0),(2,3,0),(2,0,4),(2,3,4),(0,0,0)]:
            np.testing.assert_allclose(filtered_pid(kp,ki,kd,.2).evaluate(s),kp+ki/s+kd*s/(1+.2*s),rtol=2e-13,atol=2e-13)
    def test_inactive_states_removed(self):
        self.assertEqual(len(filtered_pid(2,0,0,.1).den),1)
        self.assertEqual(len(filtered_pid(2,1,0,.1).den),2)
        self.assertEqual(len(filtered_pid(2,0,1,.1).den),2)
    def test_invalid_gains(self):
        for args in [(-1,0,0,1),(1,0,0,0),(1,np.inf,0,1)]:
            with self.assertRaises(ValueError): filtered_pid(*args)
    def test_first_order_analytic(self):
        m=feedback(TF([1],[1,1]),filtered_pid(2,0,0,.1))
        np.testing.assert_allclose(m.poles,[-3]); self.assertEqual(m.stability,'stable')
        t=np.linspace(0,4,101); _,y=signal.step(m.complementary.scipy(),T=t)
        np.testing.assert_allclose(y,2/3*(1-np.exp(-3*t)),atol=1e-12)
    def test_zero_controller_retains_unstable_plant_mode(self):
        m=feedback(TF([1],[1,-1]),filtered_pid(0,0,0,1)); self.assertEqual(m.stability,'unstable'); self.assertEqual(m.complementary.evaluate(2j),0)
    def test_unstable_cancellation_retained(self):
        m=feedback(TF([1,-1],[1,-1]),TF([1],[1])); self.assertEqual(m.stability,'unstable')
    def test_axis_is_indeterminate(self):
        m=feedback(TF([1],[1,0]),TF([0],[1])); self.assertEqual(m.stability,'near-axis / indeterminate')
    def test_singular_feedthrough(self):
        with self.assertRaises(ValueError): feedback(TF([-1],[1]),TF([1],[1]))
    def test_direct_feedthrough_well_posed(self):
        m=feedback(TF([2],[1]),TF([3],[1])); self.assertAlmostEqual(m.complementary.evaluate(1j),6/7)
    def test_four_paths_against_direct_complex_algebra(self):
        w=np.logspace(-3,3,121); s=1j*w
        for g,c in [(TF([1],[1,2,1]),filtered_pid(2,3,4,.1)),(TF([1,2],[1,3]),filtered_pid(1,0,.5,.3)),(TF([-1],[1,4]),TF([.3],[1]))]:
            a,b=g.evaluate(s),c.evaluate(s); m=feedback(g,c)
            for path,ref in [(m.sensitivity,1/(1+a*b)),(m.complementary,a*b/(1+a*b)),(m.control,b/(1+a*b)),(m.disturbance,a/(1+a*b))]:
                np.testing.assert_allclose(path.evaluate(s),ref,rtol=2e-12,atol=2e-12)
            np.testing.assert_allclose(m.sensitivity.evaluate(s)+m.complementary.evaluate(s),1,atol=2e-12)
    def test_state_space_characteristic_independent(self):
        for kp,ki in [(1,.2),(3,2),(10,5)]:
            m=feedback(TF([1],[1,2]),filtered_pid(kp,ki,0,.1))
            a=np.array([[-2-kp,ki],[-1,0]])
            np.testing.assert_allclose(np.sort_complex(m.poles),np.sort_complex(np.linalg.eigvals(a)),rtol=1e-12)
    def test_frequency_grid_and_sampled_values(self):
        m=feedback(TF([1],[1,1]),TF([2],[1]))
        w=np.array([.1,1,10]); s,t=sampled_sensitivity(m,w)
        np.testing.assert_allclose(s,np.abs((1+1j*w)/(3+1j*w)))
        np.testing.assert_allclose(t,np.abs(2/(3+1j*w)))
        for bad in [[0,1],[2,1],[1,1],[np.nan]]:
            with self.assertRaises(ValueError): sampled_sensitivity(m,bad)
