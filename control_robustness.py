"""Bounded deterministic gain/time scaling experiment, not robust certification."""
import numpy as np
from scipy import signal
from control_research import TF, feedback, sampled_sensitivity

def scaled_plant(plant, gain_factor, time_factor):
    """G_variant(s)=gain_factor*G_nominal(time_factor*s)."""
    if not np.all(np.isfinite([gain_factor,time_factor])) or min(gain_factor,time_factor)<=0:
        raise ValueError('Gain and time factors must be positive and finite')
    with np.errstate(over='ignore',invalid='ignore',under='ignore'):
        n=gain_factor*plant.num*time_factor**np.arange(len(plant.num)-1,-1,-1)
        d=plant.den*time_factor**np.arange(len(plant.den)-1,-1,-1)
    if np.any((plant.num!=0)&(n==0)) or np.any((plant.den!=0)&(d==0)):
        raise ValueError('Plant scaling underflow')
    return TF(n,d)

def robustness_grid(plant,controller,gain_pct,time_pct,points=5,horizon=20.):
    """Sample independent gain and time-scale perturbations, fixed controller.

    Report unreduced pole classification for every sampled model. Stable
    scenarios alone contribute finite-grid sensitivity and step envelopes.
    This does not certify continuous parameter ranges or unmodeled dynamics.
    """
    if not np.all(np.isfinite([gain_pct,time_pct,horizon])) or not (0<=gain_pct<=80 and 0<=time_pct<=80 and .1<=horizon<=200):
        raise ValueError('Uncertainty must be 0–80 percent and horizon 0.1–200 s')
    if points not in (3,5,7):
        raise ValueError('Grid must have 3, 5 or 7 points per nonzero dimension')
    def factors(p):
        return np.linspace(1-p/100,1+p/100,points) if p else np.array([1.])
    gs,ts=factors(gain_pct),factors(time_pct)
    t=np.linspace(0,horizon,401);w=np.logspace(-3,3,301)
    rows=[];envelope=None;nominal=None
    for tf in ts:
        for gf in gs:
            row=dict(gain_factor=float(gf),time_factor=float(tf),classification='unavailable',
                     rightmost_real=None,peak_sampled_S=None,final_error=None,peak_abs_u=None,metrics='not evaluated')
            try:
                m=feedback(scaled_plant(plant,gf,tf),controller)
                row['classification']=m.stability
                if m.poles.size:row['rightmost_real']=float(max(m.poles.real))
                if m.stability=='stable':
                    try:
                        s,_=sampled_sensitivity(m,w)
                        _,y=signal.step(m.complementary.scipy(),T=t)
                        _,u=signal.step(m.control.scipy(),T=t)
                        if not np.all(np.isfinite(y)) or not np.all(np.isfinite(u)):
                            raise ValueError('Nonfinite response')
                        row.update(peak_sampled_S=float(max(s)),final_error=float(abs(1-y[-1])),
                                   peak_abs_u=float(max(abs(u))),metrics='sampled')
                        if envelope is None:
                            envelope=(y.copy(),y.copy())
                        else:
                            np.minimum(envelope[0],y,out=envelope[0])
                            np.maximum(envelope[1],y,out=envelope[1])
                        if abs(gf-1)<1e-12 and abs(tf-1)<1e-12:nominal=y
                    except (ValueError,ArithmeticError,np.linalg.LinAlgError):
                        row['metrics']='unavailable'
            except (ValueError,ArithmeticError,np.linalg.LinAlgError):
                pass
            rows.append(row)
    return t,rows,envelope,nominal
