import unittest
import numpy as np
from control_digital import digital_pid, monte_carlo_pid

class DigitalResearchTests(unittest.TestCase):
    def test_proportional_recurrence(self):
        dt=.05; a=np.exp(-dt); b=1-a
        r=digital_pid(2,0,0,dt=dt,duration=1)
        expected=(2/3)*(1-(a-2*b)**np.arange(len(r.time)))
        np.testing.assert_allclose(r.output,expected,atol=1e-14)
        np.testing.assert_allclose(r.control,2*(1-r.output),atol=1e-14)
    def test_input_disturbance_oracle(self):
        d=np.ones(11)*.4
        r=digital_pid(0,0,0,dt=.1,duration=1,disturbance=d)
        np.testing.assert_allclose(r.output,.4*(1-np.exp(-r.time)),atol=1e-14)
    def test_noise_only_measurement(self):
        noise=np.linspace(-.2,.2,11)
        r=digital_pid(0,0,0,dt=.1,duration=1,noise=noise)
        np.testing.assert_array_equal(r.output,np.zeros(11))
        np.testing.assert_array_equal(r.measured,noise)
    def test_derivative_filter_oracle(self):
        noise=np.zeros(11);noise[1:]=.2
        r=digital_pid(0,0,1,dt=.1,duration=1,noise=noise)
        self.assertEqual(r.control[0],0)
        self.assertAlmostEqual(r.control[1],-1.)
    def test_saturation_and_antiwindup(self):
        a=digital_pid(2,2,0,limit=.3,duration=2)
        self.assertTrue(np.all(np.abs(a.control)<=.3))
        self.assertTrue(np.all(a.output>=0))
        n=len(a.time)
        d=np.zeros(n);d[n//2:]=2
        on=digital_pid(2,2,0,limit=.3,duration=2,disturbance=d)
        off=digital_pid(2,2,0,limit=.3,duration=2,disturbance=d,anti_windup=False)
        self.assertLess(on.control[-1],off.control[-1])
    def test_monte_carlo_deterministic(self):
        kw=dict(trials=8,seed=2,noise_std=.02,disturbance_step=.1)
        a=monte_carlo_pid(1,.5,.1,**kw)
        np.testing.assert_array_equal(a,monte_carlo_pid(1,.5,.1,**kw))
        self.assertEqual(a.shape,(8,5))
        self.assertTrue(np.all((a[:,:2]>=.8)&(a[:,:2]<=1.2)))
        self.assertTrue(np.all(a[:,2:]>=0))
    def test_zero_uncertainty_oracle(self):
        r=digital_pid(1,.5,0)
        e=abs(1-r.output)
        a=monte_carlo_pid(1,.5,0,uncertainty=0,trials=3)
        np.testing.assert_allclose(a[:,2],np.sum((e[:-1]+e[1:])*.01))
        np.testing.assert_array_equal(a[:,:2],np.ones((3,2)))
    def test_validation(self):
        for kw in [dict(dt=0),dict(tau=-1),dict(noise=[0]),dict(duration=1e6),dict(limit=np.inf)]:
            with self.assertRaises(ValueError):digital_pid(1,0,0,**kw)
        for kw in [dict(seed=-1),dict(trials=129),dict(uncertainty=.9),dict(trials=128,dt=.001,duration=10)]:
            with self.assertRaises(ValueError):monte_carlo_pid(1,0,0,**kw)

    def test_bounded_benchmark(self):
        from time import perf_counter
        from statistics import median
        kw=dict(trials=32,seed=17,noise_std=.02,disturbance_step=.2)
        ref=monte_carlo_pid(1,.5,.1,**kw)
        times=[]
        for _ in range(3):
            start=perf_counter()
            result=monte_carlo_pid(1,.5,.1,**kw)
            times.append((perf_counter()-start)*1000)
            np.testing.assert_array_equal(ref,result)
        print(f"V8 Monte Carlo median_ms={median(times):.3f} trials=32 repeats=3")
