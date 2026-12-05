from typing import Dict, List, Optional, Tuple
import numpy as np
from scipy import signal

MAX_POLY_DEGREE = 20


def parse_coefficients(
    coeff_str: str, max_degree: int = MAX_POLY_DEGREE
) -> Optional[np.ndarray]:
    """Converts a comma-separated string of coefficients into a normalized NumPy array.

    Rejects non-finite values and polynomials exceeding ``max_degree`` to avoid
    unbounded root-finding overhead.
    """
    try:
        coeffs = [float(x.strip()) for x in coeff_str.split(",") if x.strip() != ""]
        if not coeffs or len(coeffs) > max_degree + 1:
            return None
        arr = np.array(coeffs, dtype=float)
        if not np.all(np.isfinite(arr)):
            return None
        arr = np.trim_zeros(arr, trim="f")
        return arr if len(arr) > 0 else np.array([0.0])
    except ValueError:
        return None


def poly_to_latex(coeffs: np.ndarray) -> str:
    """Converts polynomial coefficients into clean LaTeX notation."""
    terms = []
    degree = len(coeffs) - 1
    for i, c in enumerate(coeffs):
        power = degree - i
        if abs(c) < 1e-12:
            continue

        sign = " + " if c > 0 and terms else (" - " if c < 0 and terms else ("-" if c < 0 else ""))
        abs_c = abs(c)
        coeff_str = "" if (abs(abs_c - 1.0) < 1e-9 and power > 0) else f"{abs_c:g}"
        s_str = "" if power == 0 else ("s" if power == 1 else f"s^{{{power}}}")
        terms.append(f"{sign}{coeff_str}{s_str}")

    return "".join(terms) if terms else "0"


def is_proper_tf(num: np.ndarray, den: np.ndarray) -> bool:
    """Returns True if deg(num) <= deg(den) and denominator is non-zero."""
    return bool(np.any(den) and len(num) <= len(den))


def compute_closed_loop_tf(
    num: np.ndarray,
    den: np.ndarray,
    kp: float,
    ki: float,
    kd: float,
    derivative_tau: float = 0.0,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Computes open-loop compensated L(s) = C(s)G(s) and closed-loop T(s) = L(s)/(1+L(s)).

    Handles pure PD / P when Ki is zero to avoid zero pole/zero cancellation at origin.
    When ``derivative_tau > 0`` and ``kd != 0``, applies a first-order derivative filter
    ``Kd * s / (derivative_tau * s + 1)`` so L(s) remains proper even for biproper plants.
    """
    if derivative_tau < 0 or not np.isfinite(derivative_tau):
        raise ValueError("Derivative filter time constant must be finite and nonnegative")

    has_i = abs(ki) >= 1e-12
    has_d = abs(kd) >= 1e-12

    if derivative_tau > 0.0 and has_d:
        # C(s) = Kp + Ki/s + Kd*s/(tau*s + 1)
        if not has_i:
            # (Kp*(tau*s + 1) + Kd*s) / (tau*s + 1)
            c_num = np.array([kp * derivative_tau + kd, kp], dtype=float)
            c_den = np.array([derivative_tau, 1.0], dtype=float)
        else:
            # ((Kp*s + Ki)*(tau*s + 1) + Kd*s^2) / (s*(tau*s + 1))
            c_num = np.array(
                [kp * derivative_tau + kd, kp + ki * derivative_tau, ki],
                dtype=float,
            )
            c_den = np.array([derivative_tau, 1.0, 0.0], dtype=float)
    elif not has_i:
        c_num = np.array([kd, kp], dtype=float)
        c_den = np.array([1.0], dtype=float)
    else:
        c_num = np.array([kd, kp, ki], dtype=float)
        c_den = np.array([1.0, 0.0], dtype=float)

    l_num = np.trim_zeros(np.polymul(c_num, num), trim="f")
    l_den = np.trim_zeros(np.polymul(c_den, den), trim="f")

    if len(l_num) == 0:
        l_num = np.array([0.0])
    if len(l_den) == 0:
        raise ValueError("Invalid plant denominator")

    cl_num = l_num.copy()
    cl_den = np.trim_zeros(np.polyadd(l_den, l_num), trim="f")
    if len(cl_den) == 0:
        raise ValueError("Singular feedback denominator")

    return cl_num, cl_den, l_num, l_den


def calculate_step_metrics(
    t: np.ndarray,
    y: np.ndarray,
    poles: np.ndarray,
    setpoint: float = 1.0,
    final_value: Optional[float] = None,
) -> Dict[str, Optional[float]]:
    """Calculates step response performance metrics for both positive and negative DC gains."""
    is_stable = bool(np.all(np.real(poles) < 0.0))

    if not is_stable or len(y) == 0:
        return {
            "stable": False,
            "rise_time": None,
            "settling_time": None,
            "overshoot": None,
            "peak_val": None,
            "peak_time": None,
            "steady_state": None,
            "ess": None,
            "t_10": None,
            "t_90": None,
        }

    y_ss = float(final_value) if final_value is not None else float(y[-1])
    ess = abs(setpoint - y_ss)

    rise_time = None
    t_10 = None
    t_90 = None

    if abs(y_ss) > 1e-6:
        y_norm = y / y_ss
        idx_max = int(np.argmax(y_norm))
        y_peak = float(y[idx_max])
        t_peak = float(t[idx_max]) if idx_max < len(t) else None
        overshoot = max(0.0, (float(y_norm[idx_max]) - 1.0) * 100.0)

        idx_10 = np.where(y_norm >= 0.1)[0]
        idx_90 = np.where(y_norm >= 0.9)[0]
        if len(idx_10) > 0 and len(idx_90) > 0 and idx_90[0] >= idx_10[0]:
            t_10 = float(t[idx_10[0]])
            t_90 = float(t[idx_90[0]])
            rise_time = float(t_90 - t_10)
    else:
        idx_max = int(np.argmax(np.abs(y)))
        y_peak = float(y[idx_max])
        t_peak = float(t[idx_max]) if idx_max < len(t) else None
        overshoot = 0.0

    settling_time = None
    if abs(y_ss) > 1e-6:
        tolerance = 0.02 * abs(y_ss)
        outside_band = np.where(np.abs(y - y_ss) > tolerance)[0]
        if abs(float(y[-1]) - y_ss) > tolerance:
            settling_time = None
        elif len(outside_band) == 0:
            settling_time = 0.0
        elif outside_band[-1] < len(t) - 1:
            settling_time = float(t[outside_band[-1] + 1])

    return {
        "stable": True,
        "rise_time": rise_time,
        "settling_time": settling_time,
        "overshoot": overshoot,
        "peak_val": y_peak,
        "peak_time": t_peak,
        "steady_state": y_ss,
        "ess": ess,
        "t_10": t_10,
        "t_90": t_90,
    }


def _frequency_bounds(l_sys: signal.TransferFunction) -> Tuple[float, float]:
    """Determines logarithmic frequency bounds [min_exp, max_exp] from poles, zeros, and gain."""
    min_exp = -3.0
    max_exp = 3.0
    nz_mags: List[float] = []
    for arr in (l_sys.poles, l_sys.zeros):
        if len(arr) > 0:
            mags = np.abs(arr)
            nz_mags.extend(float(m) for m in mags if np.isfinite(m) and m > 1e-9)
    if nz_mags:
        min_exp = max(-6.0, min(min_exp, float(np.floor(np.log10(min(nz_mags)))) - 2.0))
        max_exp = min(6.0, max(max_exp, float(np.ceil(np.log10(max(nz_mags)))) + 2.0))

    rel_deg = len(l_sys.den) - len(l_sys.num)
    if rel_deg > 0 and abs(l_sys.den[0]) > 0 and abs(l_sys.num[0]) > 0:
        est_w = (abs(float(l_sys.num[0])) / abs(float(l_sys.den[0]))) ** (1.0 / rel_deg)
        if np.isfinite(est_w) and est_w > 0:
            max_exp = min(6.0, max(max_exp, float(np.ceil(np.log10(est_w))) + 1.5))

    return min_exp, max_exp


def calculate_frequency_margins(l_sys: signal.TransferFunction) -> Dict[str, Optional[float]]:
    """Estimate the closest-to-zero signed margins at sampled crossings.

    Uses adaptive logarithmic-frequency interpolation; tangencies and crossings
    outside [1e-6, 1e6] rad/s are not guaranteed.
    """
    empty: Dict[str, Optional[float]] = {"pm": None, "w_gc": None, "gm": None, "w_pc": None}
    try:
        min_exp, max_exp = _frequency_bounds(l_sys)
        n_points = int(round((max_exp - min_exp) * 400)) + 1
        logw = np.linspace(min_exp, max_exp, n_points)
        w = 10**logw
        _, mag, phase = signal.bode(l_sys, w=w)

        def crossings(values: np.ndarray, target: float, other: np.ndarray):
            for i in range(len(values) - 1):
                a, b = values[i] - target, values[i + 1] - target
                if not np.all(np.isfinite([a, b, other[i], other[i + 1]])) or a == b:
                    continue
                if a * b <= 0:
                    f = -a / (b - a)
                    yield (
                        float(10 ** (logw[i] + f * (logw[i + 1] - logw[i]))),
                        float(other[i] + f * (other[i + 1] - other[i])),
                    )

        pm_candidates = [(float((p + 360) % 360 - 180), freq) for freq, p in crossings(mag, 0, phase)]
        finite_phase = phase[np.isfinite(phase)]
        gm_candidates = []
        if len(finite_phase):
            lo = int(np.floor((min(finite_phase) + 180) / 360))
            hi = int(np.ceil((max(finite_phase) + 180) / 360)) + 1
            for k in range(lo, hi):
                gm_candidates.extend([(-m, freq) for freq, m in crossings(phase, -180 + 360 * k, mag)])
        pm, w_gc = min(pm_candidates, key=lambda x: abs(x[0])) if pm_candidates else (None, None)
        gm, w_pc = min(gm_candidates, key=lambda x: abs(x[0])) if gm_candidates else (None, None)
        return {"pm": pm, "w_gc": w_gc, "gm": gm, "w_pc": w_pc}
    except (ValueError, ArithmeticError):
        return empty


def dc_gain(num: np.ndarray, den: np.ndarray) -> Optional[float]:
    if den[-1] == 0:
        return None
    value = float(num[-1] / den[-1])
    return value if np.isfinite(value) else None


def root_locus_samples(num: np.ndarray, den: np.ndarray, gains) -> List[np.ndarray]:
    """Roots of D(s)+k N(s) for nonnegative gain samples."""
    result = []
    for gain in gains:
        if not np.isfinite(gain) or gain < 0:
            raise ValueError("Gain must be finite and nonnegative")
        characteristic = np.trim_zeros(np.polyadd(den, gain * np.asarray(num)), "f")
        if not len(characteristic):
            raise ValueError("Singular characteristic polynomial")
        result.append(np.roots(characteristic))
    return result


def nyquist_samples(num: np.ndarray, den: np.ndarray, omega) -> Tuple[np.ndarray, np.ndarray]:
    """Sample L(jw) and conjugate mirror; not a full Nyquist contour."""
    omega = np.asarray(omega, dtype=float)
    if np.any(omega <= 0) or not np.all(np.isfinite(omega)):
        raise ValueError("Frequencies must be positive and finite")
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        response = np.polyval(num, 1j * omega) / np.polyval(den, 1j * omega)
    response = np.where(np.isfinite(response), response, np.nan + 1j * np.nan)
    return response, np.conjugate(response[::-1])


def simulate_saturated_pid(
    kp: float,
    ki: float,
    kd: float,
    tau: float,
    limit: float,
    dt: float = 0.01,
    duration: float = 10.0,
    anti_windup: bool = True,
    reference: float = 1.0,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Discrete PID on a unit-gain first-order plant; derivative on measurement.

    Exact zero-order-hold plant update, rectangular integral, conditional integration.
    """
    if not np.all(np.isfinite([kp, ki, kd, tau, limit, dt, duration, reference])):
        raise ValueError("All parameters must be finite")
    if min(kp, ki, kd) < 0 or min(tau, limit, dt, duration) <= 0 or duration / dt > 200000:
        raise ValueError("Invalid simulation parameters")
    t = np.arange(int(np.floor(duration / dt)) + 1) * dt
    y, u, integ = np.zeros_like(t), np.zeros_like(t), np.zeros_like(t)
    decay = np.exp(-dt / tau)
    integral = 0.0
    previous = 0.0
    for i in range(len(t)):
        error = reference - y[i]
        derivative = -(y[i] - previous) / dt
        candidate = integral + error * dt
        raw = kp * error + ki * candidate + kd * derivative
        if not anti_windup or abs(raw) <= limit or (raw > limit and error < 0) or (raw < -limit and error > 0):
            integral = candidate
        u[i] = np.clip(kp * error + ki * integral + kd * derivative, -limit, limit)
        integ[i] = integral
        previous = y[i]
        if i + 1 < len(t):
            y[i + 1] = decay * y[i] + (1 - decay) * u[i]
    return t, y, u, integ


def analyze_poles(poles: np.ndarray, labels: Optional[Dict[str, str]] = None) -> List[Dict[str, str]]:
    """Provides detailed mechanical & damping analysis for each pole in the s-plane."""
    lbl = labels or {}
    col_idx = lbl.get("col_index", "Index")
    col_real = lbl.get("col_real", "Real [σ]")
    col_imag = lbl.get("col_imag", "Imag [jω]")
    col_wn = lbl.get("col_wn", "Natural Freq [ωn]")
    col_zeta = lbl.get("col_zeta", "Damping Ratio [ζ]")
    col_mode = lbl.get("col_mode", "Dynamic Mode")
    unit_rad = lbl.get("unit_rad_s", "rad/s")

    results: List[Dict[str, str]] = []
    for i, p in enumerate(poles):
        sigma = float(np.real(p))
        omega_d = float(np.imag(p))
        wn = float(np.abs(p))
        zeta = float(-sigma / wn) if wn > 1e-9 else 0.0

        if sigma > 1e-6:
            classification = lbl.get("mode_unstable", "Unstable (RHP)")
        elif abs(sigma) <= 1e-6:
            classification = lbl.get("mode_marginal", "Marginally Stable (Imag Axis)")
        elif abs(omega_d) < 1e-6:
            classification = lbl.get("mode_real", "Real Non-oscillatory")
        elif zeta < 1.0:
            classification = f"{lbl.get('mode_underdamped', 'Underdamped')} (ζ = {zeta:.3f})"
        elif abs(zeta - 1.0) < 1e-3:
            classification = lbl.get("mode_critical", "Critically Damped")
        else:
            classification = lbl.get("mode_overdamped", "Overdamped")

        results.append({
            col_idx: f"p_{i + 1}",
            col_real: f"{sigma:.4f}",
            col_imag: f"{omega_d:+.4f}j",
            col_wn: f"{wn:.4f} {unit_rad}",
            col_zeta: f"{zeta:.4f}" if wn > 1e-9 else "N/A",
            col_mode: classification,
        })
    return results


def generate_csv_data(
    t: np.ndarray, y_ol: np.ndarray, y_cl: np.ndarray, setpoint: float = 1.0
) -> str:
    """Generates an RFC-compliant CSV dataset for external validation in MATLAB / Python."""
    header = "Time_sec,Open_Loop_Response,Closed_Loop_PID_Response,Tracking_Error\n"
    error = setpoint - y_cl
    rows = [f"{t[i]:.4f},{y_ol[i]:.6f},{y_cl[i]:.6f},{error[i]:.6f}" for i in range(len(t))]
    return header + "\n".join(rows)
