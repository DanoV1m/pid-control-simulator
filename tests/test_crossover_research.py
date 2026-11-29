import unittest
import numpy as np
from control_research import TF,crossover_candidates,gain_sweep
class CrossoverTests(unittest.TestCase):
    def test_first_order(self):
        r=crossover_candidates(TF([2],[1,1]),TF([1],[1]))
        self.assertEqual(len(r['gain_crossings']),1)
        np.testing.assert_allclose(r['gain_crossings'][0],[np.sqrt(3),120],rtol=1e-10)
        self.assertEqual(r['phase_crossings'],[])
    def test_three_poles_phase_crossing(self):
        r=crossover_candidates(TF([1],[1,3,3,1]),TF([1],[1]))
        np.testing.assert_allclose(r['phase_crossings'],[[np.sqrt(3),20*np.log10(8)]],rtol=1e-10)
    def test_beyond_old_grid(self):
        r=crossover_candidates(TF([20000],[1,10000]),TF([1],[1]))
        self.assertAlmostEqual(r['gain_crossings'][0][0],10000*np.sqrt(3),places=6)
    def test_degenerate_constant(self):
        r=crossover_candidates(TF([1],[1]),TF([1],[1]))
        self.assertEqual(r['gain_crossings'],[]);self.assertEqual(len(r['warnings']),2)
    def test_no_positive_real_phase_crossing(self):
        r=crossover_candidates(TF([1],[1,1]),TF([1],[1]))
        self.assertEqual(r['phase_crossings'],[])
    def test_sweep_against_analytic_poles(self):
        r=gain_sweep(TF([1],[1,-1]),TF([1],[1]),[0,.5,1,2])
        np.testing.assert_allclose([x['rightmost_real'] for x in r],[1,.5,0,-1])
        self.assertEqual([x['classification'] for x in r],['unstable','unstable','near-axis / indeterminate','stable'])
    def test_singular_and_invalid_sweep(self):
        r=gain_sweep(TF([-1],[1]),TF([1],[1]),[0,1,2])
        self.assertEqual(r[1]['classification'],'unavailable')
        with self.assertRaises(ValueError):gain_sweep(TF([1],[1]),TF([1],[1]),[-1])
