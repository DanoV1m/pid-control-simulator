"""V7 reliability and bounded load checks; timing is diagnostic, not a gate."""
import unittest
from time import perf_counter
from statistics import median
import numpy as np
from scipy import signal
from control_research import TF, feedback
from control_robustness import scaled_plant, robustness_grid

class PerformanceReliabilityTests(unittest.TestCase):
    def test_normalization_underflow_numerator(self):
        with self.assertRaisesRegex(ValueError, 'underflows'):
            TF([1e-300], [1e300, 1e300])

    def test_normalization_underflow_denominator(self):
        with self.assertRaisesRegex(ValueError, 'underflows'):
            TF([1e300], [1e300, 1e-300])

    def test_valid_small_coefficient_and_zero(self):
        m = TF([1e-100, 0], [1e100, 1e100])
        self.assertEqual(m.num[0], 1e-200)
        self.assertEqual(m.num[1], 0)

    def test_max_grid_reference_envelope(self):
        for p, c in [(TF([1], [1, 1]), TF([2], [1])),
                     (TF([1], [1, -1]), TF([2], [1])),
                     (TF([1], np.poly(-np.arange(1., 11.))), TF([1], [1]))]:
            with self.subTest(den=p.den.tolist()):
                t, rows, envelope, nominal = robustness_grid(p,c,80,20,7,5)
                self.assertEqual(len(rows),49)
                reference=[]
                for row in rows:
                    m=feedback(scaled_plant(p,row['gain_factor'],row['time_factor']),c)
                    self.assertEqual(row['classification'],m.stability)
                    if m.stability=='stable':
                        _, y=signal.step(m.complementary.scipy(),T=t)
                        reference.append(y)
                        self.assertEqual(row['metrics'],'sampled')
                self.assertTrue(reference)
                stack=np.stack(reference)
                np.testing.assert_array_equal(envelope[0],np.min(stack,axis=0))
                np.testing.assert_array_equal(envelope[1],np.max(stack,axis=0))
                self.assertIsNotNone(nominal)

    def test_repeated_load_determinism(self):
        p,c=TF([1],[1,1]),TF([2],[1])
        t,rows,e,n=robustness_grid(p,c,20,20,7,5)
        timings=[]
        for _ in range(5):
            start=perf_counter()
            t2,rows2,e2,n2=robustness_grid(p,c,20,20,7,5)
            timings.append((perf_counter()-start)*1000)
            self.assertEqual(rows,rows2)
            for a,b in zip((t,*e,n),(t2,*e2,n2)):
                np.testing.assert_array_equal(a,b)
        print(f'V7 49-case grid median_ms={median(timings):.3f}; repeats=5')
