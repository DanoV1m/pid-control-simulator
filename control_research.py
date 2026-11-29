"""Proper continuous-time PID research model, separate from ideal PID UI."""
from dataclasses import dataclass
import numpy as np
from scipy import signal

MAX_ORDER = 12

def _poly(values, name):
    a = np.asarray(values)
    if a.ndim != 1 or not a.size or a.size > MAX_ORDER + 1 or not np.isrealobj(a):
        raise ValueError(f'{name}: expected real coefficient vector of order <= {MAX_ORDER}')
    a = np.asarray(a, dtype=float)
    if not np.all(np.isfinite(a)):
        raise ValueError(f'{name}: nonfinite coefficient')
    a = np.trim_zeros(a, 'f')
    return a if a.size else np.array([0.])

@dataclass(frozen=True)
class TF:
    num: np.ndarray
    den: np.ndarray

    def __post_init__(self):
        n, d = _poly(self.num, 'numerator'), _poly(self.den, 'denominator')
        if not np.any(d) or len(n) > len(d):
            raise ValueError('Expected proper transfer function with nonzero denominator')
        with np.errstate(over='ignore', invalid='ignore', divide='ignore'):
            n, d = n/d[0], d/d[0]
        if not np.all(np.isfinite(n)) or not np.all(np.isfinite(d)):
            raise ValueError('Normalization exceeds floating-point range')
        n.setflags(write=False); d.setflags(write=False)
        object.__setattr__(self, 'num', n); object.__setattr__(self, 'den', d)

    def evaluate(self, s):
        with np.errstate(divide='ignore', invalid='ignore', over='ignore'):
            return np.polyval(self.num, s)/np.polyval(self.den, s)

    def scipy(self):
        return signal.TransferFunction(self.num, self.den)

def filtered_pid(kp, ki, kd, tau):
    """C=kp+ki/s+kd*s/(1+tau*s); omit inactive dynamic terms."""
    v = np.asarray([kp,ki,kd,tau], dtype=float)
    if not np.all(np.isfinite(v)) or np.any(v[:3]<0) or tau<=0:
        raise ValueError('Gains must be finite and nonnegative; tau must be positive')
    if kd == 0:
        return TF([kp,ki],[1,0]) if ki else TF([kp],[1])
    if ki == 0:
        return TF([kp*tau+kd,kp],[tau,1])
    return TF([kp*tau+kd,kp+ki*tau,ki],[tau,1,0])

@dataclass(frozen=True)
class Feedback:
    sensitivity: TF
    complementary: TF
    control: TF
    disturbance: TF
    characteristic: np.ndarray
    poles: np.ndarray
    stability: str

def feedback(plant, controller, axis_tol=1e-8):
    """Unity negative feedback. Retain unreduced characteristic roots.

    Classification concerns the specified polynomial realization, not a
    robust stability certificate; common factors are not cancelled.
    """
    if not np.isfinite(axis_tol) or axis_tol<=0:
        raise ValueError('Positive finite axis tolerance required')
    n,d,c,q = plant.num,plant.den,controller.num,controller.den
    with np.errstate(over='ignore', invalid='ignore'):
        dq, nc = np.polymul(d,q), np.polymul(n,c)
        p = np.polyadd(dq,nc)
    if not np.all(np.isfinite(p)):
        raise ValueError('Characteristic polynomial exceeds numerical range')
    if len(p)!=len(dq) or abs(p[0]) <= 1e-12*max(abs(dq[0]), abs(nc[0]) if len(nc)==len(dq) else 0):
        raise ValueError('Singular or nearly singular algebraic feedback')
    scale = p[0]
    p = p/scale
    poles = np.roots(p)
    if not np.all(np.isfinite(poles)):
        raise ValueError('Nonfinite characteristic roots')
    tol = axis_tol*np.maximum(1, np.abs(poles))
    state = ('unstable' if np.any(poles.real>tol) else
             'near-axis / indeterminate' if np.any(poles.real>=-tol) else 'stable')
    return Feedback(TF(dq/scale,p), TF(nc/scale,p), TF(np.polymul(c,d)/scale,p),
                    TF(np.polymul(n,q)/scale,p), p, poles, state)

def sampled_sensitivity(model, omega):
    """Finite-grid |S| and |T|, not an exact H-infinity norm."""
    w=np.asarray(omega,dtype=float)
    if w.ndim!=1 or not 1<=w.size<=20000 or not np.all(np.isfinite(w)) or np.any(w<=0) or np.any(np.diff(w)<=0):
        raise ValueError('Expected strictly increasing positive finite frequency grid')
    s=model.sensitivity.evaluate(1j*w); t=model.complementary.evaluate(1j*w)
    if not np.all(np.isfinite(s)) or not np.all(np.isfinite(t)):
        raise ValueError('Nonfinite frequency response')
    return np.abs(s), np.abs(t)
