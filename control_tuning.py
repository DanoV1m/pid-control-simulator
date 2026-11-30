"""Controlled first-order, delay-free tuning experiment; not a general autotuner."""
import numpy as np
from scipy import signal
from control_research import TF, filtered_pid, feedback

def _positive(*values):
    if not np.all(np.isfinite(values)) or min(values)<=0:
        raise ValueError('Expected positive finite model and design parameters')

def imc_pi(gain, time_constant, lam):
    """Direct synthesis / IMC PI for positive first-order plant without delay."""
    _positive(gain,time_constant,lam)
    return (time_constant/(gain*lam),1/(gain*lam),0.)

def pole_placement_pi(gain,time_constant,omega,zeta):
    """Match T*s^2+(1+K*Kp)*s+K*Ki to desired second-order polynomial."""
    _positive(gain,time_constant,omega,zeta)
    kp=(2*zeta*omega*time_constant-1)/gain
    if kp<0:
        raise ValueError('Requested poles require negative proportional gain')
    return (kp,time_constant*omega**2/gain,0.)

def compare_tuning(gain,time_constant,lam,zeta,manual,tau):
    """Same finite horizon and sample times for all valid stable candidates.

    Outputs are linear unit-step response and control effort. No saturation,
    disturbance, noise, robustness or continuous peak guarantee.
    """
    _positive(gain,time_constant,lam,zeta,tau)
    if not (.1<=gain<=10 and .2<=time_constant<=10 and .2<=lam/time_constant<=2 and .5<=zeta<=2 and .001<=tau<=2):
        raise ValueError('Model/design outside controlled experiment bounds')
    plant=TF([gain],[time_constant,1])
    t=np.linspace(0,12*max(time_constant,lam,lam/zeta),2001)
    specs=[('Manual filtered PID',tuple(manual)),('IMC PI',imc_pi(gain,time_constant,lam))]
    try:
        specs.append(('Pole placement PI',pole_placement_pi(gain,time_constant,1/lam,zeta)))
    except ValueError:
        specs.append(('Pole placement PI',None))
    rows=[]; curves={}
    for method,gains in specs:
        row=dict(method=method,Kp=None,Ki=None,Kd=None,status='unavailable',
                 IAE=None,overshoot_pct=None,final_error=None,peak_abs_u=None)
        if gains is None:
            row['status']='requires negative Kp'
            rows.append(row);continue
        row.update(zip(('Kp','Ki','Kd'),gains))
        try:
            model=feedback(plant,filtered_pid(*gains,tau))
            row['status']=model.stability
            if model.stability=='stable':
                _,y=signal.step(model.complementary.scipy(),T=t)
                _,u=signal.step(model.control.scipy(),T=t)
                if not np.all(np.isfinite(y)) or not np.all(np.isfinite(u)):
                    raise ValueError('Nonfinite sampled response')
                error=np.abs(1-y)
                iae=float(np.sum((error[:-1]+error[1:])*np.diff(t)/2))
                row.update(IAE=iae,overshoot_pct=float(max(0,np.max(y)-1)*100),
                           final_error=float(error[-1]),peak_abs_u=float(np.max(np.abs(u))))
                curves[method]=(y,u)
        except (ValueError,ArithmeticError,np.linalg.LinAlgError):
            row['status']='unavailable'
        rows.append(row)
    return t,rows,curves
