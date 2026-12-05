import unittest
import numpy as np
from pid_simulator.engine import (
    auto_tune_pid,
    compute_closed_loop_tf,
    generate_matlab_script,
    generate_python_script,
    root_locus_samples,
    simulate_general_saturated_pid,
    sort_root_locus_branches,
)


class AdvancedFeaturesTests(unittest.TestCase):
    def test_imc_auto_tune_stabilizes_second_order_plant(self):
        num = np.array([1.0])
        den = np.array([1.0, 2.0, 10.0])
        for method in ("imc_smooth", "imc_fast"):
            kp, ki, kd = auto_tune_pid(num, den, method=method)
            self.assertGreater(kp, 0.0)
            self.assertGreater(ki, 0.0)
            _, cl_den, _, _ = compute_closed_loop_tf(num, den, kp, ki, kd)
            self.assertTrue(np.all(np.real(np.roots(cl_den)) < 0.0))

    def test_zn_freq_auto_tune_third_order_plant(self):
        num = np.array([1.0])
        den = np.array([1.0, 3.0, 3.0, 1.0])
        kp, ki, kd = auto_tune_pid(num, den, method="zn_freq")
        self.assertAlmostEqual(kp, 0.6 * 8.0, places=1)
        self.assertGreater(ki, 0.0)
        self.assertGreater(kd, 0.0)

    def test_auto_tune_rejects_unstable_plant(self):
        with self.assertRaises(ValueError):
            auto_tune_pid(np.array([1.0]), np.array([1.0, -1.0, 2.0]), method="imc_smooth")

    def test_connected_root_locus_branches(self):
        gains = np.linspace(0.0, 10.0, 50)
        roots = root_locus_samples(np.array([1.0]), np.array([1.0, 3.0, 2.0]), gains)
        branches = sort_root_locus_branches(roots)
        self.assertIsNotNone(branches)
        self.assertEqual(branches.shape, (50, 2))
        diffs = np.abs(np.diff(branches, axis=0))
        self.assertLess(np.max(diffs), 1.5)

    def test_general_saturated_pid_second_order_anti_windup(self):
        num = np.array([1.0])
        den = np.array([1.0, 2.0, 10.0])
        _, _, u_no, i_no = simulate_general_saturated_pid(
            num, den, kp=8.0, ki=15.0, kd=1.5, limit=2.0, duration=8.0, anti_windup=False
        )
        _, _, u_aw, i_aw = simulate_general_saturated_pid(
            num, den, kp=8.0, ki=15.0, kd=1.5, limit=2.0, duration=8.0, anti_windup=True
        )
        self.assertLessEqual(np.max(np.abs(u_no)), 2.0 + 1e-9)
        self.assertLessEqual(np.max(np.abs(u_aw)), 2.0 + 1e-9)
        self.assertGreater(np.max(np.abs(i_no)), np.max(np.abs(i_aw)))

    def test_script_generators(self):
        m_script = generate_matlab_script(np.array([1.0]), np.array([1.0, 2.0, 10.0]), 8.0, 12.0, 1.5, 0.0, 12.0)
        py_script = generate_python_script(np.array([1.0]), np.array([1.0, 2.0, 10.0]), 8.0, 12.0, 1.5, 0.0, 12.0)
        self.assertIn("pid(8, 12, 1.5)", m_script)
        self.assertIn("feedback(L, 1)", m_script)
        self.assertIn("signal.TransferFunction", py_script)
