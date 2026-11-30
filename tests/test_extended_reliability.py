"""Extended V7 QA: isolated Linux RSS measurement and numerical boundaries."""
import json
import subprocess
import sys
import unittest
from pathlib import Path
import numpy as np
from control_research import TF, feedback, sampled_sensitivity
from control_robustness import robustness_grid, scaled_plant

class ExtendedReliabilityTests(unittest.TestCase):
    @unittest.skipUnless(sys.platform.startswith('linux'), 'Linux RSS units required')
    def test_isolated_process_memory(self):
        # Each order runs in a fresh process; peak includes Python and native libraries.
        program = """
import json, resource, sys
import numpy as np
from control_research import TF
from control_robustness import robustness_grid
order=int(sys.argv[1])
p=TF([1],np.poly(-np.arange(1.,order+1)))
c=TF([1],[1])
before=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
for _ in range(5):
    t,rows,e,n=robustness_grid(p,c,20,20,7,5)
    assert len(rows)==49 and all(r['metrics']=='sampled' for r in rows)
    assert np.all(np.isfinite(e))
after=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
print(json.dumps(dict(order=order,baseline_kib=before,peak_kib=after,increase_kib=after-before)))
"""
        for order in (1,10):
            out=subprocess.check_output([sys.executable,'-c',program,str(order)],
                cwd=Path(__file__).resolve().parents[1],text=True,timeout=120)
            m=json.loads(out.strip().splitlines()[-1])
            self.assertGreater(m['baseline_kib'],0)
            self.assertGreaterEqual(m['peak_kib'],m['baseline_kib'])
            print('V7 RSS '+json.dumps(m,sort_keys=True))

    def test_grid_boundaries_and_one_axis(self):
        p,c=TF([1],[1,1]),TF([2],[1])
        for gain,time,points in [(80,0,7),(0,80,7),(0,0,3)]:
            t,rows,e,n=robustness_grid(p,c,gain,time,points,.1)
            self.assertEqual(len(rows),points if gain or time else 1)
            self.assertTrue(all(r['metrics']=='sampled' for r in rows))
            self.assertTrue(np.all(e[0]<=n))
            self.assertTrue(np.all(n<=e[1]))
            self.assertAlmostEqual(t[-1],.1)

    def test_scaled_plant_extreme_rejection(self):
        with self.assertRaisesRegex(ValueError,'underflow'):
            scaled_plant(TF([1e-300],[1,1]),1e-300,1)
        with self.assertRaises(ValueError):
            scaled_plant(TF([1],[1,1]),1,float('inf'))

    def test_frequency_grid_limits(self):
        m=feedback(TF([1],[1,1]),TF([2],[1]))
        w=np.geomspace(.001,1000,20000)
        s,t=sampled_sensitivity(m,w)
        np.testing.assert_allclose(s,np.abs((1+1j*w)/(3+1j*w)),rtol=1e-12)
        np.testing.assert_allclose(t,np.abs(2/(3+1j*w)),rtol=1e-12)
        with self.assertRaises(ValueError):
            sampled_sensitivity(m,np.geomspace(.001,1000,20001))
