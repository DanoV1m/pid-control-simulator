from typing import Dict, Tuple
import numpy as np
import pandas as pd
import streamlit as st
from scipy import signal

from pid_simulator.components import render_glass_metric_cards, render_hero, render_math_cards
from pid_simulator.engine import (
    analyze_poles,
    auto_tune_pid,
    calculate_frequency_margins,
    calculate_step_metrics,
    compute_closed_loop_tf,
    dc_gain,
    generate_csv_data,
    generate_matlab_script,
    generate_python_script,
    is_proper_tf,
    nyquist_samples,
    parse_coefficients,
    root_locus_samples,
    simulate_general_saturated_pid,
    simulate_saturated_pid,
    sort_root_locus_branches,
)
from pid_simulator.i18n import PRESETS, TRANSLATIONS
from pid_simulator.plots import (
    create_bode_figure,
    create_nyquist_figure,
    create_pole_zero_figure,
    create_root_locus_figure,
    create_saturation_figures,
    create_step_response_figure,
)
from pid_simulator.styles import CUSTOM_CSS, RTL_CSS, render_block_diagram_svg


@st.cache_data(show_spinner=False)
def _cached_lti_simulation(
    num_tuple: Tuple[float, ...],
    den_tuple: Tuple[float, ...],
    kp: float,
    ki: float,
    kd: float,
    derivative_tau: float,
    t_final: float,
) -> Dict:
    num = np.array(num_tuple, dtype=float)
    den = np.array(den_tuple, dtype=float)
    ol_sys = signal.TransferFunction(num, den)
    cl_num, cl_den, l_num, l_den = compute_closed_loop_tf(
        num, den, kp, ki, kd, derivative_tau=derivative_tau
    )
    if len(cl_num) > len(cl_den):
        raise ValueError("Improper closed-loop transfer function")

    cl_sys = signal.TransferFunction(cl_num, cl_den)
    l_sys = signal.TransferFunction(l_num, l_den)
    t_axis = np.linspace(0, t_final, 1400)
    t_ol, y_ol = signal.step(ol_sys, T=t_axis)
    t_cl, y_cl = signal.step(cl_sys, T=t_axis)
    if not np.all(np.isfinite(y_ol)) or not np.all(np.isfinite(y_cl)):
        raise ValueError("Response exceeds numerical range")

    ol_poles = np.roots(den)
    ol_zeros = np.roots(num) if len(num) > 1 else np.array([])
    cl_poles = np.roots(cl_den)
    cl_zeros = np.roots(cl_num) if len(cl_num) > 1 else np.array([])

    return {
        "ol_sys": ol_sys,
        "l_sys": l_sys,
        "cl_num": cl_num,
        "cl_den": cl_den,
        "l_num": l_num,
        "l_den": l_den,
        "t_axis": t_axis,
        "t_ol": t_ol,
        "y_ol": y_ol,
        "t_cl": t_cl,
        "y_cl": y_cl,
        "ol_poles": ol_poles,
        "ol_zeros": ol_zeros,
        "cl_poles": cl_poles,
        "cl_zeros": cl_zeros,
        "ol_metrics": calculate_step_metrics(t_ol, y_ol, ol_poles, final_value=dc_gain(num, den)),
        "cl_metrics": calculate_step_metrics(t_cl, y_cl, cl_poles, final_value=dc_gain(cl_num, cl_den)),
        "margins": calculate_frequency_margins(l_sys),
    }


@st.cache_data(show_spinner=False)
def _cached_root_locus(
    l_num_tuple: Tuple[float, ...], l_den_tuple: Tuple[float, ...], max_gain: float
):
    gains = np.concatenate(([0.0], np.geomspace(max_gain / 10000, max_gain, 250)))
    roots = root_locus_samples(np.array(l_num_tuple), np.array(l_den_tuple), gains)
    branches = sort_root_locus_branches(roots)
    points = [(float(k), float(p.real), float(p.imag)) for k, group in zip(gains, roots) for p in group]
    return pd.DataFrame(points, columns=["Gain", "Real", "Imaginary"]), branches, gains


@st.cache_data(show_spinner=False)
def _cached_nyquist(l_num_tuple: Tuple[float, ...], l_den_tuple: Tuple[float, ...]):
    return nyquist_samples(np.array(l_num_tuple), np.array(l_den_tuple), np.logspace(-4, 4, 1500))


@st.cache_data(show_spinner=False)
def _cached_saturation_first_order(kp: float, ki: float, kd: float, tau: float, limit: float, duration: float):
    tt, yy_no, _, ii_no = simulate_saturated_pid(kp, ki, kd, tau, limit, duration=duration, anti_windup=False)
    _, yy_aw, _, ii_aw = simulate_saturated_pid(kp, ki, kd, tau, limit, duration=duration, anti_windup=True)
    return tt, yy_no, ii_no, yy_aw, ii_aw


@st.cache_data(show_spinner=False)
def _cached_saturation_general(
    num_tuple: Tuple[float, ...],
    den_tuple: Tuple[float, ...],
    kp: float,
    ki: float,
    kd: float,
    limit: float,
    duration: float,
):
    num_arr = np.array(num_tuple, dtype=float)
    den_arr = np.array(den_tuple, dtype=float)
    tt, yy_no, _, ii_no = simulate_general_saturated_pid(
        num_arr, den_arr, kp, ki, kd, limit, duration=duration, anti_windup=False
    )
    _, yy_aw, _, ii_aw = simulate_general_saturated_pid(
        num_arr, den_arr, kp, ki, kd, limit, duration=duration, anti_windup=True
    )
    return tt, yy_no, ii_no, yy_aw, ii_aw


def main() -> None:
    st.set_page_config(
        page_title="Control Systems & PID Simulator | SaaS Dashboard",
        layout="wide",
        initial_sidebar_state="auto",
    )
    st.html(CUSTOM_CSS)

    if "kp_slider" not in st.session_state:
        st.session_state["kp_slider"] = 8.0
    if "ki_slider" not in st.session_state:
        st.session_state["ki_slider"] = 12.0
    if "kd_slider" not in st.session_state:
        st.session_state["kd_slider"] = 1.5
    if "last_pid_mode" not in st.session_state:
        st.session_state["last_pid_mode"] = "Full PID"

    with st.sidebar:
        st.html(
            """
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 14px;">
                <div style="width: 32px; height: 32px; border-radius: 8px; background: linear-gradient(135deg, rgba(0, 210, 255, 0.25) 0%, rgba(59, 130, 246, 0.25) 100%); border: 1px solid rgba(0, 210, 255, 0.45); display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 13px; color: #00D2FF; font-family: 'JetBrains Mono', monospace;">CS</div>
                <div>
                    <div style="font-weight: 800; font-size: 1.15rem; color: #F8FAFC; letter-spacing: -0.01em;">CONTROL DESK</div>
                    <div style="font-size: 0.7rem; color: #00D2FF; font-family: 'JetBrains Mono';">AUTONOMOUS LTI ENGINE</div>
                </div>
            </div>
            """
        )

        lang_choice = st.radio(
            "Interface Language / שפה",
            options=["English", "עברית"],
            index=0,
            horizontal=True,
        )
        current_lang = "en" if lang_choice == "English" else "he"
        t_dict = TRANSLATIONS[current_lang]
        if current_lang == "he":
            st.html(RTL_CSS)

        st.divider()
        st.html(f'<div class="sidebar-section-badge">{t_dict["section_plant"]}</div>')
        selected_preset = st.selectbox(t_dict["preset_label"], list(PRESETS[current_lang].keys()))
        default_num, default_den = PRESETS[current_lang][selected_preset]
        num_str = st.text_input(t_dict["num_label"], value=default_num, help=t_dict["num_help"])
        den_str = st.text_input(t_dict["den_label"], value=default_den, help=t_dict["den_help"])

        st.divider()
        st.html(f'<div class="sidebar-section-badge">{t_dict["section_pid"]}</div>')
        pid_mode = st.radio(
            t_dict["quick_modes"],
            options=["Full PID", "PI (Kd = 0)", "PD (Ki = 0)", "P-Only"],
            index=0,
            horizontal=True,
        )

        if pid_mode != st.session_state["last_pid_mode"]:
            st.session_state["last_pid_mode"] = pid_mode
            st.session_state["kp_slider"] = 8.0
            st.session_state["ki_slider"] = 12.0 if pid_mode in ["Full PID", "PI (Kd = 0)"] else 0.0
            st.session_state["kd_slider"] = 1.5 if pid_mode in ["Full PID", "PD (Ki = 0)"] else 0.0

        tune_method_map = {
            "IMC (Smooth)": "imc_smooth",
            "IMC (Fast)": "imc_fast",
            "Ziegler-Nichols (Freq)": "zn_freq",
        }
        selected_tune = st.selectbox(t_dict["autotune_label"], list(tune_method_map.keys()))
        autotune_clicked = st.button(t_dict["autotune_btn"], use_container_width=True)

        if autotune_clicked:
            tune_num = parse_coefficients(num_str)
            tune_den = parse_coefficients(den_str)
            if tune_num is not None and tune_den is not None:
                try:
                    t_kp, t_ki, t_kd = auto_tune_pid(
                        tune_num, tune_den, method=tune_method_map[selected_tune]
                    )
                    st.session_state["kp_slider"] = t_kp
                    st.session_state["ki_slider"] = t_ki if pid_mode in ["Full PID", "PI (Kd = 0)"] else 0.0
                    st.session_state["kd_slider"] = t_kd if pid_mode in ["Full PID", "PD (Ki = 0)"] else 0.0
                    st.success(f"{t_dict['autotune_ok']} Kp={t_kp}, Ki={st.session_state['ki_slider']}, Kd={st.session_state['kd_slider']}")
                except ValueError as exc:
                    st.warning(str(exc))

        kp = st.slider(t_dict["kp_label"], min_value=0.0, max_value=60.0, step=0.1, key="kp_slider")
        ki = st.slider(
            t_dict["ki_label"],
            min_value=0.0,
            max_value=50.0,
            step=0.1,
            key="ki_slider",
            disabled=(pid_mode in ["PD (Ki = 0)", "P-Only"]),
        )
        kd = st.slider(
            t_dict["kd_label"],
            min_value=0.0,
            max_value=20.0,
            step=0.05,
            key="kd_slider",
            disabled=(pid_mode in ["PI (Kd = 0)", "P-Only"]),
        )

        st.divider()
        st.html(f'<div class="sidebar-section-badge">{t_dict["section_sim"]}</div>')
        t_final = st.slider(t_dict["t_final_label"], min_value=2.0, max_value=60.0, value=12.0, step=1.0)
        show_ol_curve = st.checkbox(t_dict["show_ol_label"], value=True)

    render_hero(t_dict)

    with st.expander(t_dict["diagram_expander"], expanded=False):
        render_block_diagram_svg()

    num = parse_coefficients(num_str)
    den = parse_coefficients(den_str)
    if num is None or den is None:
        st.error(t_dict["err_invalid_coeffs"])
        st.stop()

    if not is_proper_tf(num, den):
        st.error(t_dict["err_improper"])
        st.stop()

    if pid_mode in ["PD (Ki = 0)", "P-Only"]:
        ki = 0.0
    if pid_mode in ["PI (Kd = 0)", "P-Only"]:
        kd = 0.0

    derivative_tau = 0.05 if (len(num) == len(den) and abs(kd) >= 1e-12) else 0.0
    if derivative_tau > 0.0:
        st.info(t_dict["info_deriv_filter"])

    num_tuple = tuple(float(x) for x in num)
    den_tuple = tuple(float(x) for x in den)

    try:
        sim = _cached_lti_simulation(
            num_tuple,
            den_tuple,
            kp,
            ki,
            kd,
            derivative_tau,
            t_final,
        )
    except (ValueError, ArithmeticError, np.linalg.LinAlgError) as exc:
        st.error(f"{t_dict['sim_unavailable']} {exc}")
        st.stop()

    render_math_cards(
        num, den, sim["cl_num"], sim["cl_den"], kp, ki, kd, pid_mode, derivative_tau, t_dict
    )
    st.html("<div style='margin-top: 14px;'></div>")

    st.markdown(f"### {t_dict['metrics_title']}")
    if not sim["cl_metrics"]["stable"]:
        st.error(t_dict["unstable_banner"])

    render_glass_metric_cards(sim["cl_metrics"], lang=current_lang)

    with st.expander(t_dict["open_loop_expander"], expanded=False):
        render_glass_metric_cards(sim["ol_metrics"], lang=current_lang)

    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(
        [
            t_dict["tab_step"],
            t_dict["tab_pz"],
            t_dict["tab_bode"],
            t_dict["tab_poles"],
            t_dict["tab_root_locus"],
            t_dict["tab_nyquist"],
            t_dict["tab_saturation"],
        ]
    )

    with tab1:
        fig_step = create_step_response_figure(
            sim["t_ol"], sim["y_ol"], sim["t_cl"], sim["y_cl"], sim["cl_metrics"],
            show_ol=show_ol_curve, lang=current_lang,
        )
        st.plotly_chart(fig_step, use_container_width=True)
        dl1, dl2, dl3 = st.columns(3)
        with dl1:
            st.download_button(
                label=t_dict["download_csv"],
                data=generate_csv_data(sim["t_axis"], sim["y_ol"], sim["y_cl"]),
                file_name="pid_simulation_dataset.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with dl2:
            st.download_button(
                label=t_dict["download_matlab"],
                data=generate_matlab_script(num, den, kp, ki, kd, derivative_tau, t_final),
                file_name="pid_simulation.m",
                mime="text/plain",
                use_container_width=True,
            )
        with dl3:
            st.download_button(
                label=t_dict["download_python"],
                data=generate_python_script(num, den, kp, ki, kd, derivative_tau, t_final),
                file_name="pid_simulation.py",
                mime="text/x-python",
                use_container_width=True,
            )

    with tab2:
        fig_pz = create_pole_zero_figure(
            sim["ol_poles"], sim["ol_zeros"], sim["cl_poles"], sim["cl_zeros"], lang=current_lang
        )
        st.plotly_chart(fig_pz, use_container_width=True)
        st.caption(t_dict["pz_caption"])

    with tab3:
        fig_bode = create_bode_figure(sim["ol_sys"], sim["l_sys"], sim["margins"], lang=current_lang)
        st.plotly_chart(fig_bode, use_container_width=True)
        st.caption(t_dict["bode_caption"])

    with tab4:
        st.markdown(f"#### {t_dict['poles_heading']}")
        df_poles = pd.DataFrame(analyze_poles(sim["cl_poles"], labels=t_dict))
        st.dataframe(df_poles, use_container_width=True, hide_index=True)

    with tab5:
        st.caption(t_dict["rl_caption"])
        max_gain = st.number_input(t_dict["rl_max_gain"], min_value=0.01, max_value=1000.0, value=10.0)
        try:
            df_rl, branches, gains = _cached_root_locus(
                tuple(float(x) for x in sim["l_num"]),
                tuple(float(x) for x in sim["l_den"]),
                max_gain,
            )
            if not df_rl.empty:
                st.plotly_chart(
                    create_root_locus_figure(df_rl, branches=branches, gains=gains, lang=current_lang),
                    use_container_width=True,
                )
            else:
                st.info(t_dict["rl_empty"])
        except ValueError as exc:
            st.warning(str(exc))

    with tab6:
        st.caption(t_dict["nyq_caption"])
        positive, negative = _cached_nyquist(
            tuple(float(x) for x in sim["l_num"]),
            tuple(float(x) for x in sim["l_den"]),
        )
        st.plotly_chart(create_nyquist_figure(positive, negative, lang=current_lang), use_container_width=True)

    with tab7:
        st.caption(t_dict["sat_caption"])
        sat_mode = st.selectbox(
            t_dict["sat_model_select"],
            [t_dict["sat_model_selected"], t_dict["sat_model_first_order"]],
        )
        actuator_limit = st.number_input(t_dict["sat_limit"], min_value=0.1, max_value=50.0, value=2.0)
        if sat_mode == t_dict["sat_model_selected"]:
            tt, yy_no, ii_no, yy_aw, ii_aw = _cached_saturation_general(
                num_tuple, den_tuple, kp, ki, kd, actuator_limit, max(0.1, t_final)
            )
        else:
            tau = st.number_input(t_dict["sat_tau"], min_value=0.1, max_value=20.0, value=1.0)
            tt, yy_no, ii_no, yy_aw, ii_aw = _cached_saturation_first_order(
                kp, ki, kd, tau, actuator_limit, max(0.1, t_final)
            )
        fig_out, fig_int = create_saturation_figures(tt, yy_no, ii_no, yy_aw, ii_aw, lang=current_lang)
        st.plotly_chart(fig_out, use_container_width=True)
        st.plotly_chart(fig_int, use_container_width=True)


if __name__ == "__main__":
    main()
