"""V8 discrete PID research: bounded, first-order ZOH plant, reproducible trials."""
from dataclasses import dataclass
import numpy as np

@dataclass(frozen=True)
class DigitalResult:
    time: np.ndarray
    output: np.ndarray
    control: np.ndarray
    measured: np.ndarray

def digital_pid(kp, ki, kd, *, gain=1., tau=1., dt=.02, duration=5.,
                derivative_tau=.1, limit=10., reference=1., disturbance=None,
                noise=None, anti_windup=True):
    """Derivative on measurement; backward-Euler derivative filter.
    Conditional integral update. Input disturbance is held with control
    over each sample; noise affects measurement only. No continuous proof.
    """
    vals=np.asarray([kp,ki,kd,gain,tau,dt,duration,derivative_tau,limit,reference],float)
    if not np.all(np.isfinite(vals)) or min(kp,ki,kd)<0 or min(gain,tau,dt,duration,derivative_tau,limit)<=0:
        raise ValueError('Expected finite positive scales and nonnegative PID gains')
    if duration<dt or duration/dt>20000:
        raise ValueError('Expected 1 to 20000 time intervals')
    n=int(np.floor(duration/dt))+1
    def samples(v):
        a=np.zeros(n) if v is None else np.asarray(v,dtype=float)
        if a.shape!=(n,) or not np.all(np.isfinite(a)):
            raise ValueError('Expected one finite value per time sample')
        return a
    d,v=samples(disturbance),samples(noise)
    t=np.arange(n)*dt
    y=np.zeros(n);u=np.zeros(n);m=np.zeros(n)
    a=np.exp(-dt/tau);b=-gain*np.expm1(-dt/tau)
    integral=0.;derivative=0.;previous=v[0]
    for i in range(n):
        m[i]=y[i]+v[i]
        error=reference-m[i]
        derivative=(derivative_tau*derivative + m[i]-previous)/(derivative_tau+dt)
        candidate=integral+dt*error
        raw=kp*error+ki*candidate-kd*derivative
        if not np.isfinite(raw) or not np.isfinite(candidate) or not np.isfinite(derivative):
            raise ValueError('Nonfinite controller state')
        if not anti_windup or abs(raw)<=limit or (raw>limit and error<0) or (raw<-limit and error>0):
            integral=candidate
        u[i]=np.clip(kp*error+ki*integral-kd*derivative,-limit,limit)
        previous=m[i]
        if i+1<n:
            y[i+1]=a*y[i]+b*(u[i]+d[i])
            if not np.isfinite(y[i+1]):
                raise ValueError('Nonfinite plant state')
    return DigitalResult(t,y,u,m)

def monte_carlo_pid(kp,ki,kd,*, gain=1.,tau=1.,uncertainty=.2,noise_std=0.,
                    disturbance_step=0.,trials=32,seed=17,dt=.02,duration=5.,
                    derivative_tau=.1,limit=10.):
    """Independent uniform gain/time-scale factors; Gaussian sample noise.
    Finite-horizon empirical IAE, RMS control and final absolute error.
    Not a probability-of-stability estimate or worst-case certificate.
    """
    if not isinstance(trials,(int,np.integer)) or isinstance(trials,bool) or not 1<=trials<=128:
        raise ValueError('Expected 1 to 128 trials')
    if not isinstance(seed,(int,np.integer)) or isinstance(seed,bool) or not 0<=seed<=2**32-1:
        raise ValueError('Expected uint32 seed')
    if not np.all(np.isfinite([uncertainty,noise_std,disturbance_step,dt,duration])) or not 0<=uncertainty<=.8 or noise_std<0 or dt<=0 or duration<dt or duration/dt>20000:
        raise ValueError('Invalid uncertainty or sample settings')
    n=int(np.floor(duration/dt))+1
    if n*trials>500000:
        raise ValueError('Trial sample budget exceeded')
    rng=np.random.default_rng(seed)
    factors=rng.uniform(1-uncertainty,1+uncertainty,(trials,2))
    d=np.zeros(n);d[n//2:]=disturbance_step
    rows=np.empty((trials,5))
    for i,(g,q) in enumerate(factors):
        r=digital_pid(kp,ki,kd,gain=gain*g,tau=tau*q,dt=dt,duration=duration,
                      derivative_tau=derivative_tau,limit=limit,
                      disturbance=d,noise=rng.normal(0,noise_std,n))
        e=np.abs(1-r.output)
        # Scale RMS to avoid unnecessary squaring overflow.
        scale=np.max(np.abs(r.control))
        rms=scale*np.sqrt(np.mean((r.control/scale)**2)) if scale else 0.
        rows[i]=g,q,np.sum((e[:-1]/2+e[1:]/2)*dt),rms,e[-1]
    if not np.all(np.isfinite(rows)):
        raise ValueError('Nonfinite trial metrics')
    return rows
