from typing import Dict, Optional
import numpy as np
import streamlit as st

from pid_simulator.engine import poly_to_latex
from pid_simulator.i18n import TRANSLATIONS


def render_hero(t_dict: Dict[str, str]) -> None:
    """Renders the top hero header banner."""
    st.html(
        f"""
        <div class="hero-container">
            <div class="hero-badge">● {t_dict['badge']}</div>
            <h1 class="hero-title">{t_dict['title']}</h1>
            <p class="hero-subtitle">{t_dict['subtitle']}</p>
            <div class="hero-telemetry-pill">● {t_dict['status_engine']}</div>
        </div>
        """
    )


def render_math_cards(
    num: np.ndarray,
    den: np.ndarray,
    cl_num: np.ndarray,
    cl_den: np.ndarray,
    kp: float,
    ki: float,
    kd: float,
    pid_mode: str,
    derivative_tau: float,
    t_dict: Dict[str, str],
) -> None:
    """Renders the three glassmorphism LaTeX transfer-function cards."""
    plant_order = len(den) - 1
    cl_order = len(cl_den) - 1
    col_m1, col_m2, col_m3 = st.columns(3)

    with col_m1:
        st.html(
            f"""
            <div class="math-card">
                <div class="math-card-header">
                    <span class="math-card-tag">{t_dict['eq_plant']}</span>
                    <span class="math-card-badge">{t_dict['order_label']}: {plant_order}</span>
                </div>
            </div>
            """
        )
        st.latex(rf"G(s) = \frac{{{poly_to_latex(num)}}}{{{poly_to_latex(den)}}}")

    with col_m2:
        st.html(
            f"""
            <div class="math-card">
                <div class="math-card-header">
                    <span class="math-card-tag">{t_dict['eq_pid']}</span>
                    <span class="math-card-badge">{t_dict['mode_label']}: {pid_mode}</span>
                </div>
            </div>
            """
        )
        if derivative_tau > 0.0 and abs(kd) >= 1e-12:
            d_term = rf"\frac{{{kd:g}s}}{{{derivative_tau:g}s + 1}}"
        else:
            d_term = rf"{kd:g}s"
        if abs(ki) < 1e-12:
            st.latex(rf"C(s) = {kp:g} + {d_term}")
        else:
            st.latex(rf"C(s) = {kp:g} + \frac{{{ki:g}}}{{s}} + {d_term}")

    with col_m3:
        st.html(
            f"""
            <div class="math-card">
                <div class="math-card-header">
                    <span class="math-card-tag">{t_dict['eq_closed_loop']}</span>
                    <span class="math-card-badge">{t_dict['order_label']}: {cl_order}</span>
                </div>
            </div>
            """
        )
        st.latex(rf"T(s) = \frac{{{poly_to_latex(cl_num)}}}{{{poly_to_latex(cl_den)}}}")


def render_glass_metric_cards(metrics: Dict[str, Optional[float]], lang: str = "en") -> None:
    """Renders glassmorphic KPI metric cards with localized labels and status badges."""
    t_dict = TRANSLATIONS[lang]

    if metrics["stable"]:
        stability_html = f"""
        <div class="metric-glass-card">
            <div class="metric-header">
                <span class="metric-title">{t_dict['stability_badge']}</span>
                <span class="pulse-dot-green"></span>
            </div>
            <div class="metric-number" style="color: #10B981; font-size: 1.35rem;">{t_dict['status_stable']}</div>
            <div class="metric-subtext"><span class="pill-optimal">{t_dict['lhp_poles']}</span></div>
        </div>
        """
    else:
        stability_html = f"""
        <div class="metric-glass-card" style="border-color: rgba(239, 68, 68, 0.4);">
            <div class="metric-header">
                <span class="metric-title">{t_dict['stability_badge']}</span>
                <span class="pulse-dot-red"></span>
            </div>
            <div class="metric-number" style="color: #EF4444; font-size: 1.35rem;">{t_dict['status_unstable']}</div>
            <div class="metric-subtext"><span class="pill-danger">{t_dict['rhp_poles']}</span></div>
        </div>
        """

    tr_val = f"{metrics['rise_time']:.3f} s" if metrics["rise_time"] is not None else "N/A"
    tr_html = f"""
    <div class="metric-glass-card">
        <div class="metric-header">
            <span class="metric-title">{t_dict['rise_time']}</span>
            <span class="pill-info">10% → 90%</span>
        </div>
        <div class="metric-number">{tr_val}</div>
        <div class="metric-subtext">{t_dict['transient_response']}</div>
    </div>
    """

    ts_val = f"{metrics['settling_time']:.3f} s" if metrics["settling_time"] is not None else t_dict["not_settled"]
    ts_pill = "pill-optimal" if metrics["settling_time"] is not None else "pill-warning"
    ts_html = f"""
    <div class="metric-glass-card">
        <div class="metric-header">
            <span class="metric-title">{t_dict['settling_time']}</span>
            <span class="{ts_pill}">{t_dict['band_2pct']}</span>
        </div>
        <div class="metric-number">{ts_val}</div>
        <div class="metric-subtext">{t_dict['target_tolerance']}</div>
    </div>
    """

    if metrics["overshoot"] is not None:
        mp_val = f"{metrics['overshoot']:.1f}%"
        if metrics["overshoot"] <= 5.0:
            mp_pill = f'<span class="pill-optimal">{t_dict["optimal"]}</span>'
        elif metrics["overshoot"] <= 20.0:
            mp_pill = f'<span class="pill-warning">{t_dict["moderate"]}</span>'
        else:
            mp_pill = f'<span class="pill-danger">{t_dict["high_peak"]}</span>'
    else:
        mp_val = "N/A"
        mp_pill = f'<span class="pill-danger">{t_dict["unbounded"]}</span>'

    mp_html = f"""
    <div class="metric-glass-card">
        <div class="metric-header">
            <span class="metric-title">{t_dict['overshoot']}</span>
            {mp_pill}
        </div>
        <div class="metric-number">{mp_val}</div>
        <div class="metric-subtext">{t_dict['peak_deviation']}</div>
    </div>
    """

    if metrics["ess"] is not None:
        ess_val = f"{metrics['ess']:.4f}"
        ess_pill = (
            f'<span class="pill-optimal">{t_dict["zero_error"]}</span>'
            if metrics["ess"] < 0.001
            else f'<span class="pill-warning">{t_dict["offset"]}</span>'
        )
    else:
        ess_val = "N/A"
        ess_pill = f'<span class="pill-danger">{t_dict["divergent"]}</span>'

    ess_html = f"""
    <div class="metric-glass-card">
        <div class="metric-header">
            <span class="metric-title">{t_dict['ess']}</span>
            {ess_pill}
        </div>
        <div class="metric-number">{ess_val}</div>
        <div class="metric-subtext">|r(t) - y(∞)|</div>
    </div>
    """

    st.html(
        f"""
        <div class="metrics-grid">
            {stability_html}
            {tr_html}
            {ts_html}
            {mp_html}
            {ess_html}
        </div>
        """
    )
