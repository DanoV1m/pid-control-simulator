import unittest
from pathlib import Path

import numpy as np

from scripts.portfolio_demo import cases, svg


class PortfolioDemoTests(unittest.TestCase):
    def test_curves_match_independent_closed_form(self):
        t, result = cases()
        p, p_metrics = result['P']
        pi, pi_metrics = result['PI']
        np.testing.assert_allclose(p, 0.5 * (1 - np.exp(-2 * t)), atol=1e-10)
        delta = 1.0
        p1, p2 = (-2 + delta) / 2, (-2 - delta) / 2
        e1, e2 = (p1 + 1) / delta, -(p2 + 1) / delta
        np.testing.assert_allclose(pi, 1 - e1 * np.exp(p1*t) - e2 * np.exp(p2*t), atol=1e-10)
        self.assertAlmostEqual(p_metrics['ess'], .5)
        self.assertAlmostEqual(pi_metrics['ess'], 0)
        self.assertGreater(pi_metrics['settling_time'], p_metrics['settling_time'])
        self.assertTrue(p_metrics['stable'] and pi_metrics['stable'])

    def test_readme_metrics_and_chart_reproduce(self):
        t, result = cases()
        repo = Path(__file__).resolve().parents[1]
        chart = repo / 'docs/assets/pid-step-demo.svg'
        self.assertEqual(chart.read_text(encoding='utf-8'), svg(t, result))
        readme = (repo / 'README.md').read_text(encoding='utf-8')
        for name, kp, ki in [('P', 1, 0), ('PI', 1, .75)]:
            _, metrics = result[name]
            row = (f"| {name} | {kp}, {ki}, 0 | {metrics['steady_state']:.2f} | "
                   f"{metrics['ess']:.2f} | {metrics['settling_time']:.2f} s |")
            self.assertIn(row, readme)
