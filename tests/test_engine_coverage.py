"""Exercise uncovered public control-engine contracts, without mocking solvers."""
import unittest
import numpy as np
from control_engine import (parse_coefficients, poly_to_latex, compute_closed_loop_tf,
    calculate_step_metrics, dc_gain, root_locus_samples, nyquist_samples, simulate_saturated_pid)

class EngineCoverageTests(unittest.TestCase):
    def test_parser_and_polynomial_labels(self):
        for raw in ("", " , ", "invalid"):
            self.assertIsNone(parse_coefficients(raw))
        np.testing.assert_array_equal(parse_coefficients("0, 0, 2, -1"),[2,-1])
        self.assertEqual(poly_to_latex(np.array([-1,0,2,-3])),"-s^{3} + 2s - 3")
        self.assertEqual(poly_to_latex(np.array([0,0])),"0")
        self.assertEqual(poly_to_latex(np.array([1,-1,1])),"s^{2} - s + 1")

    def test_feedback_degenerate_cases(self):
        n,d,_,_=compute_closed_loop_tf([1],[1,1],0,0,0)
        np.testing.assert_array_equal(n,[0])
        np.testing.assert_array_equal(d,[1,1])
        with self.assertRaisesRegex(ValueError,'Invalid plant denominator'):
            compute_closed_loop_tf([1],[0],1,0,0)
        with self.assertRaisesRegex(ValueError,'Singular feedback'):
            compute_closed_loop_tf([-1],[1],1,0,0)

    def test_metrics_known_samples(self):
        t=np.array([0.,1.,2.,3.,4.])
        m=calculate_step_metrics(t,np.array([0.,.2,.95,1.1,1.]),np.array([-1.]),final_value=1.)
        self.assertAlmostEqual(m['overshoot'],10)
        self.assertEqual(m['rise_time'],1)
        self.assertEqual(m['settling_time'],4)
        self.assertEqual(m['peak_time'],3)
        m=calculate_step_metrics(t,np.ones(5),np.array([-1.]),final_value=1.)
        self.assertEqual(m['settling_time'],0)
        m=calculate_step_metrics(t,-np.ones(5),np.array([-1.]),final_value=-1.)
        self.assertEqual(m['overshoot'],0)
        self.assertIsNone(m['rise_time'])
        m=calculate_step_metrics(t,np.zeros(5),np.array([-1.]),final_value=0.)
        self.assertIsNone(m['settling_time'])
        self.assertFalse(calculate_step_metrics(t,np.array([]),np.array([-1.]))['stable'])

    def test_frequency_boundaries(self):
        self.assertIsNone(dc_gain([1],[1,0]))
        self.assertIsNone(dc_gain([float('inf')],[1]))
        for k in [-1,float('inf')]:
            with self.assertRaises(ValueError):
                root_locus_samples([1],[1,1],[k])
        for w in [[0],[float('nan')]]:
            with self.assertRaises(ValueError):
                nyquist_samples([1],[1,1],w)
        p,n=nyquist_samples([1],[1,0,1],[1])
        self.assertTrue(np.isnan(p[0]))
        self.assertTrue(np.isnan(n[0]))

    def test_saturation_nonfinite_and_negative_reference(self):
        with self.assertRaises(ValueError):
            simulate_saturated_pid(float('nan'),1,0,1,1)
        t,y,u,i=simulate_saturated_pid(2,2,0,1,.5,duration=.5,reference=-1)
        self.assertTrue(np.all(np.abs(u)<=.5))
        self.assertAlmostEqual(i[-1],0)
        self.assertLess(y[-1],0)
