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


def _positive_roots(poly):
    """Candidate positive real polynomial roots; numerical, not symbolic certification."""
    p=np.trim_zeros(np.asarray(poly,dtype=float),'b')
    if not p.size:
        return None
    if not np.all(np.isfinite(p)):
        raise ValueError('Nonfinite crossover polynomial')
    roots=np.polynomial.polynomial.polyroots(p/np.max(np.abs(p)))
    candidates=sorted(float(r.real) for r in roots if r.real>0 and abs(r.imag)<=1e-6*r.real)
    distinct=[]
    for x in candidates:
        if not distinct or abs(x-distinct[-1])>1e-5*max(x,distinct[-1]):
            distinct.append(x)
    return distinct

def crossover_candidates(plant, controller):
    """Positive finite crossover candidates from polynomials in omega squared.

    Numerical roots and residual checks; ill-conditioned, repeated or nearly
    coincident roots may be missed. DC, infinity and axis singularities excluded.
    """
    n=np.polymul(plant.num,controller.num)[::-1]
    d=np.polymul(plant.den,controller.den)[::-1]
    def reflected(a):
        return a*(-1.)**np.arange(len(a))
    gain=np.polynomial.polynomial.polysub(np.convolve(n,reflected(n)),np.convolve(d,reflected(d)))
    phase=np.convolve(n,reflected(d))
    gp=gain[::2]*(-1.)**np.arange(len(gain[::2]))
    pp=phase[1::2]*(-1.)**np.arange(len(phase[1::2]))
    gr,pr=_positive_roots(gp),_positive_roots(pp)
    warnings=[]
    if gr is None: warnings.append('Unity magnitude polynomial is identically zero; crossings not isolated.')
    if pr is None: warnings.append('Imaginary part polynomial is identically zero; phase crossings not isolated.')
    def response(x):
        w=np.sqrt(x); den=np.polynomial.polynomial.polyval(1j*w,d)
        scale=np.polynomial.polynomial.polyval(w,np.abs(d))
        if not np.isfinite(scale) or abs(den)<=1e-10*scale:
            return w,None
        v=np.polynomial.polynomial.polyval(1j*w,n)/den
        return w,v if np.isfinite(v) else None
    gains=[]; phases=[]
    for x in gr or []:
        w,v=response(x)
        if v is None or abs(abs(v)-1)>1e-5:
            warnings.append('Rejected gain candidate: singular or excessive residual.')
            continue
        pm=(np.angle(v,deg=True)+360)%360-180
        gains.append((float(w),float(pm)))
    for x in pr or []:
        w,v=response(x)
        if v is None or abs(v.imag)>1e-5*abs(v) or v==0:
            warnings.append('Rejected phase candidate: singular or excessive residual.')
            continue
        if v.real<0:
            phases.append((float(w),float(-20*np.log10(abs(v)))))
    return {'gain_crossings':gains,'phase_crossings':phases,'warnings':warnings}

def gain_sweep(plant, controller, factors):
    """Scale all controller coefficients together, not independent uncertainty."""
    a=np.asarray(factors,dtype=float)
    if a.ndim!=1 or not 1<=a.size<=1000 or not np.all(np.isfinite(a)) or np.any(a<0):
        raise ValueError('Expected up to 1000 nonnegative finite gain factors')
    results=[]
    for k in a:
        try:
            model=feedback(plant,TF(controller.num*k,controller.den))
            maximum=float(np.max(model.poles.real)) if model.poles.size else None
            results.append({'factor':float(k),'rightmost_real':maximum,'classification':model.stability})
        except (ValueError,ArithmeticError,np.linalg.LinAlgError):
            results.append({'factor':float(k),'rightmost_real':None,'classification':'unavailable'})
    return results
