import unittest
import numpy as np
from scipy import signal
from pid_simulator.engine import (
    analyze_poles,
    calculate_step_metrics,
    compute_closed_loop_tf,
    dc_gain,
    generate_csv_data,
    is_proper_tf,
    parse_coefficients,
    poly_to_latex,
)


class EngineTests(unittest.TestCase):
    def test_nonfinite_and_zero(self):
        self.assertIsNone(parse_coefficients("nan,1"))
        self.assertIsNone(parse_coefficients("inf"))
        np.testing.assert_array_equal(parse_coefficients("0"), [0])

    def test_max_degree_limit(self):
        too_long = ", ".join(["1"] * 22)
        self.assertIsNone(parse_coefficients(too_long))
        exact_limit = ", ".join(["1"] * 21)
        self.assertIsNotNone(parse_coefficients(exact_limit))

    def test_p_control(self):
        n, d, _, _ = compute_closed_loop_tf(np.array([1]), np.array([1, 1]), 2, 0, 0)
        np.testing.assert_allclose(n, [2])
        np.testing.assert_allclose(d, [1, 3])
        self.assertAlmostEqual(dc_gain(n, d), 2 / 3)

    def test_filtered_derivative_biproper(self):
        cl_n, cl_d, l_n, l_d = compute_closed_loop_tf(
            np.array([1.0, 1.0]), np.array([1.0, 2.0]), 1.0, 0.0, 1.0, derivative_tau=0.05
        )
        self.assertTrue(is_proper_tf(l_n, l_d))
        self.assertTrue(is_proper_tf(cl_n, cl_d))

    def test_boundary_poles(self):
        for pole in [0, 1e-9, 1j]:
            self.assertFalse(calculate_step_metrics(np.array([0, 1]), np.array([0, 1]), np.array([pole]))["stable"])

    def test_short_window(self):
        t = np.linspace(0, 5, 100)
        result = calculate_step_metrics(t, 1 - np.exp(-t / 10), np.array([-0.1]), final_value=1)
        self.assertEqual(result["steady_state"], 1)
        self.assertIsNone(result["settling_time"])
        self.assertIsNone(result["rise_time"])

    def test_negative_dc_gain_metrics(self):
        cl_n, cl_d, _, _ = compute_closed_loop_tf(np.array([-1.0]), np.array([1.0, 1.0]), 0.5, 0.0, 0.0)
        t = np.linspace(0, 15, 1500)
        _, y = signal.step(signal.TransferFunction(cl_n, cl_d), T=t)
        result = calculate_step_metrics(t, y, np.roots(cl_d), final_value=dc_gain(cl_n, cl_d))
        self.assertTrue(result["stable"])
        self.assertAlmostEqual(result["steady_state"], -1.0)
        self.assertIsNotNone(result["rise_time"])
        self.assertGreater(result["rise_time"], 0.0)
        self.assertAlmostEqual(result["overshoot"], 0.0, places=2)

    def test_poly_to_latex_and_helpers(self):
        self.assertEqual(poly_to_latex(np.array([1.0, -2.0, 0.0])), "s^{2} - 2s")
        self.assertEqual(poly_to_latex(np.array([0.0])), "0")
        poles_info = analyze_poles(np.array([-1.0 + 2.0j, -1.0 - 2.0j, 0.5]))
        self.assertEqual(len(poles_info), 3)
        self.assertEqual(poles_info[2]["Dynamic Mode"], "Unstable (RHP)")
        csv_text = generate_csv_data(np.array([0.0, 1.0]), np.array([0.0, 0.5]), np.array([0.0, 0.9]))
        self.assertIn("Time_sec,Open_Loop_Response,Closed_Loop_PID_Response,Tracking_Error", csv_text)
        self.assertIn("1.0000,0.500000,0.900000,0.100000", csv_text)


if __name__ == "__main__":
    unittest.main()
