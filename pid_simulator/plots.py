from typing import Dict, Optional
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import signal

from pid_simulator.i18n import TRANSLATIONS


def apply_cyber_theme(
    fig: go.Figure,
    title: Optional[str] = None,
    height: int = 480,
    hovermode: str = "closest",
) -> go.Figure:
    """Applies a consistent dark-cyber Plotly layout across all simulator tabs."""
    layout_kwargs = dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(12, 17, 29, 0.75)",
        hovermode=hovermode,
        hoverlabel=dict(
            bgcolor="#111827",
            font_size=12,
            font_family="JetBrains Mono",
            bordercolor="rgba(0, 210, 255, 0.4)",
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(color="#CBD5E1", size=11),
        ),
        margin=dict(l=45, r=40, t=65, b=45),
        height=height,
    )
    if title is not None:
        layout_kwargs["title"] = dict(
            text=title,
            font=dict(size=15, color="#F8FAFC", family="Inter"),
        )
    fig.update_layout(**layout_kwargs)
    fig.update_xaxes(showgrid=True, gridcolor="#1E293B", zerolinecolor="#334155", color="#94A3B8")
    fig.update_yaxes(showgrid=True, gridcolor="#1E293B", zerolinecolor="#334155", color="#94A3B8")
    return fig


def create_step_response_figure(
    t_ol: np.ndarray,
    y_ol: np.ndarray,
    t_cl: np.ndarray,
    y_cl: np.ndarray,
    metrics: Dict[str, Optional[float]],
    show_ol: bool = True,
    lang: str = "en",
) -> go.Figure:
    """Builds a dark cyber themed step response chart with dynamic y_ss settling band."""
    t_dict = TRANSLATIONS[lang]
    fig = go.Figure()
    t_max = max(float(t_cl[-1]), float(t_ol[-1])) if show_ol else float(t_cl[-1])

    fig.add_hline(
        y=1.0,
        line=dict(color="#10B981", width=1.8, dash="dash"),
        annotation=dict(
            text=t_dict["setpoint_label"],
            font=dict(color="#10B981", size=11, family="JetBrains Mono"),
            bgcolor="rgba(10, 14, 23, 0.8)",
            bordercolor="rgba(16, 185, 129, 0.4)",
            borderwidth=1,
            xanchor="left",
        ),
    )

    y_ss = metrics.get("steady_state")
    band_center = float(y_ss) if (metrics.get("stable") and y_ss is not None and abs(y_ss) > 1e-6) else 1.0
    band_half = 0.02 * abs(band_center)
    fig.add_hrect(
        y0=band_center - band_half,
        y1=band_center + band_half,
        fillcolor="rgba(16, 185, 129, 0.08)",
        line_width=0,
        annotation=dict(
            text=t_dict["settling_band_label"],
            font=dict(color="rgba(16, 185, 129, 0.85)", size=10, family="JetBrains Mono"),
            xanchor="right",
        ),
    )

    if show_ol:
        fig.add_trace(
            go.Scatter(
                x=t_ol,
                y=y_ol,
                mode="lines",
                name=t_dict["ol_curve"],
                line=dict(color="#64748B", width=2.0, dash="dot"),
                hovertemplate="G(s): <b>%{y:.4f}</b> @ %{x:.3f}s<extra></extra>",
            )
        )

    fig.add_trace(
        go.Scatter(
            x=t_cl,
            y=y_cl,
            mode="lines",
            name=t_dict["cl_curve"],
            line=dict(color="#00D2FF", width=3.2),
            hovertemplate="T(s): <b>%{y:.4f}</b> @ %{x:.3f}s<extra></extra>",
        )
    )

    if metrics["stable"] and metrics["peak_val"] is not None and metrics["peak_time"] is not None:
        if metrics["overshoot"] is not None and metrics["overshoot"] > 0.5:
            fig.add_trace(
                go.Scatter(
                    x=[metrics["peak_time"]],
                    y=[metrics["peak_val"]],
                    mode="markers+text",
                    name="Mp",
                    marker=dict(symbol="star", size=12, color="#F59E0B", line=dict(color="#FFFFFF", width=1.5)),
                    text=[f" Mp: +{metrics['overshoot']:.1f}% (tp={metrics['peak_time']:.2f}s)"],
                    textposition="top right",
                    textfont=dict(color="#F59E0B", size=11, family="JetBrains Mono"),
                    hoverinfo="skip",
                )
            )

    if metrics["stable"] and metrics["t_10"] is not None and metrics["t_90"] is not None and y_ss is not None:
        fig.add_trace(
            go.Scatter(
                x=[metrics["t_10"], metrics["t_90"]],
                y=[0.1 * y_ss, 0.9 * y_ss],
                mode="markers",
                name="10%-90%",
                marker=dict(symbol="diamond", size=8, color="#38BDF8"),
                hoverinfo="skip",
                showlegend=False,
            )
        )

    apply_cyber_theme(fig, title=t_dict["step_title"], height=480, hovermode="x unified")
    fig.update_xaxes(title_text=t_dict["time_axis"], range=[0, t_max])
    fig.update_yaxes(title_text=t_dict["amp_axis"])
    return fig


def create_pole_zero_figure(
    ol_poles: np.ndarray,
    ol_zeros: np.ndarray,
    cl_poles: np.ndarray,
    cl_zeros: np.ndarray,
    lang: str = "en",
) -> go.Figure:
    """Builds an avionics-inspired complex s-plane pole-zero radar map."""
    t_dict = TRANSLATIONS[lang]
    fig = go.Figure()

    all_re = np.concatenate([np.real(ol_poles), np.real(cl_poles), [0.0]])
    all_im = np.concatenate([np.imag(ol_poles), np.imag(cl_poles), [0.0]])
    for z in (ol_zeros, cl_zeros):
        if len(z) > 0:
            all_re = np.concatenate([all_re, np.real(z)])
            all_im = np.concatenate([all_im, np.imag(z)])

    max_re = max(2.0, float(np.max(np.abs(all_re))) * 1.3)
    max_im = max(3.0, float(np.max(np.abs(all_im))) * 1.3)
    limit = max(max_re, max_im)

    fig.add_shape(type="rect", x0=-limit, x1=0, y0=-limit, y1=limit, fillcolor="rgba(16, 185, 129, 0.04)", line_width=0, layer="below")
    fig.add_shape(type="rect", x0=0, x1=limit, y0=-limit, y1=limit, fillcolor="rgba(239, 68, 68, 0.04)", line_width=0, layer="below")

    fig.add_vline(
        x=0,
        line=dict(color="#EF4444", width=2.0, dash="dash"),
        annotation=dict(
            text=t_dict["stab_boundary"],
            font=dict(color="#EF4444", size=10, family="JetBrains Mono"),
            bgcolor="rgba(10, 14, 23, 0.8)",
            bordercolor="rgba(239, 68, 68, 0.4)",
            borderwidth=1,
            xanchor="left",
        ),
    )

    zeta_x = np.linspace(-limit, 0, 50)
    fig.add_trace(
        go.Scatter(
            x=np.concatenate([zeta_x, [0], zeta_x]),
            y=np.concatenate([-zeta_x, [0], zeta_x]),
            mode="lines",
            line=dict(color="#334155", width=1.0, dash="dot"),
            hoverinfo="skip",
            showlegend=False,
        )
    )

    fig.add_trace(
        go.Scatter(
            x=np.real(ol_poles),
            y=np.imag(ol_poles),
            mode="markers",
            name="Open-Loop Poles (×)",
            marker=dict(symbol="x", size=11, color="#64748B", line=dict(width=2)),
            hovertemplate="<b>G(s) Pole:</b> %{x:.3f} + %{y:.3f}j<extra></extra>",
        )
    )

    if len(ol_zeros) > 0:
        fig.add_trace(
            go.Scatter(
                x=np.real(ol_zeros),
                y=np.imag(ol_zeros),
                mode="markers",
                name="Open-Loop Zeros (○)",
                marker=dict(symbol="circle-open", size=10, color="#64748B", line=dict(width=2)),
                hovertemplate="<b>G(s) Zero:</b> %{x:.3f} + %{y:.3f}j<extra></extra>",
            )
        )

    fig.add_trace(
        go.Scatter(
            x=np.real(cl_poles),
            y=np.imag(cl_poles),
            mode="markers",
            name="Closed-Loop PID Poles (×)",
            marker=dict(symbol="x", size=14, color="#00D2FF", line=dict(width=2.8)),
            hovertemplate="<b>T(s) Pole:</b> %{x:.4f} + %{y:.4f}j<extra></extra>",
        )
    )

    if len(cl_zeros) > 0:
        fig.add_trace(
            go.Scatter(
                x=np.real(cl_zeros),
                y=np.imag(cl_zeros),
                mode="markers",
                name="Closed-Loop Zeros (○)",
                marker=dict(symbol="circle-open", size=11, color="#10B981", line=dict(width=2.5)),
                hovertemplate="<b>T(s) Zero:</b> %{x:.4f} + %{y:.4f}j<extra></extra>",
            )
        )

    apply_cyber_theme(fig, title=t_dict["pz_title"], height=480)
    fig.update_xaxes(title_text=t_dict["real_axis"], range=[-limit, limit * 0.4])
    fig.update_yaxes(title_text=t_dict["imag_axis"], range=[-limit * 0.9, limit * 0.9])
    return fig


def create_bode_figure(
    ol_sys: signal.TransferFunction,
    l_sys: signal.TransferFunction,
    margins: Dict[str, Optional[float]],
    lang: str = "en",
) -> go.Figure:
    """Builds an engineering frequency response Bode diagram with stability margins."""
    t_dict = TRANSLATIONS[lang]
    w = np.logspace(-2, 3, 800)
    w_ol, mag_ol, phase_ol = signal.bode(ol_sys, w=w)
    w_l, mag_l, phase_l = signal.bode(l_sys, w=w)

    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.12,
        subplot_titles=(t_dict["bode_mag_sub"], t_dict["bode_phase_sub"]),
    )

    fig.add_trace(
        go.Scatter(
            x=w_ol, y=mag_ol, mode="lines", name="G(jω)",
            line=dict(color="#64748B", width=1.8, dash="dot"),
            hovertemplate="G(jω): <b>%{y:.2f} dB</b> @ %{x:.2f} rad/s<extra></extra>",
        ),
        row=1, col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=w_l, y=mag_l, mode="lines", name="L(jω) = C(jω)G(jω)",
            line=dict(color="#00D2FF", width=2.8),
            hovertemplate="L(jω): <b>%{y:.2f} dB</b> @ %{x:.2f} rad/s<extra></extra>",
        ),
        row=1, col=1,
    )
    fig.add_hline(y=0.0, line=dict(color="#10B981", width=1.5, dash="dash"), row=1, col=1)

    fig.add_trace(
        go.Scatter(
            x=w_ol, y=phase_ol, mode="lines", name="G Phase",
            line=dict(color="#64748B", width=1.8, dash="dot"), showlegend=False,
            hovertemplate="∠G: <b>%{y:.1f}°</b> @ %{x:.2f} rad/s<extra></extra>",
        ),
        row=2, col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=w_l, y=phase_l, mode="lines", name="L Phase",
            line=dict(color="#00D2FF", width=2.8), showlegend=False,
            hovertemplate="∠L: <b>%{y:.1f}°</b> @ %{x:.2f} rad/s<extra></extra>",
        ),
        row=2, col=1,
    )
    fig.add_hline(y=-180.0, line=dict(color="#EF4444", width=1.5, dash="dash"), row=2, col=1)

    if margins["pm"] is not None and margins["w_gc"] is not None:
        fig.add_vline(
            x=margins["w_gc"],
            line=dict(color="#10B981", width=1.2, dash="dot"),
            annotation=dict(
                text=f" PM = {margins['pm']:.1f}° (@ {margins['w_gc']:.2f} rad/s)",
                font=dict(color="#10B981", size=10, family="JetBrains Mono"),
                xanchor="left",
            ),
            row=2, col=1,
        )

    if margins["gm"] is not None and margins["w_pc"] is not None and not np.isinf(margins["gm"]):
        fig.add_vline(
            x=margins["w_pc"],
            line=dict(color="#F59E0B", width=1.2, dash="dot"),
            annotation=dict(
                text=f" GM = {margins['gm']:.1f} dB (@ {margins['w_pc']:.2f} rad/s)",
                font=dict(color="#F59E0B", size=10, family="JetBrains Mono"),
                xanchor="left",
            ),
            row=1, col=1,
        )

    apply_cyber_theme(fig, title=None, height=540, hovermode="x unified")
    fig.update_layout(legend=dict(y=1.06), margin=dict(l=45, r=40, t=75, b=45))
    fig.update_xaxes(type="log", row=1, col=1)
    fig.update_xaxes(type="log", title_text=t_dict["freq_axis"], row=2, col=1)
    fig.update_yaxes(title_text=t_dict["mag_axis"], row=1, col=1)
    fig.update_yaxes(title_text=t_dict["phase_axis"], row=2, col=1)
    return fig


def create_root_locus_figure(
    df: pd.DataFrame,
    branches: Optional[np.ndarray] = None,
    gains: Optional[np.ndarray] = None,
    lang: str = "en",
) -> go.Figure:
    """Builds a dark cyber themed Root Locus plot with connected branches when available."""
    t_dict = TRANSLATIONS[lang]
    palette = ["#00D2FF", "#10B981", "#F59E0B", "#A78BFA", "#F472B6", "#38BDF8"]

    if branches is not None and gains is not None:
        fig = go.Figure()
        for b_idx in range(branches.shape[1]):
            color = palette[b_idx % len(palette)]
            pts = branches[:, b_idx]
            fig.add_trace(
                go.Scatter(
                    x=pts.real,
                    y=pts.imag,
                    mode="lines",
                    name=f"Branch {b_idx + 1}",
                    line=dict(color=color, width=2.4),
                    customdata=gains,
                    hovertemplate="<b>σ:</b> %{x:.3f}, <b>jω:</b> %{y:.3f}<br>k=%{customdata:.3f}<extra></extra>",
                )
            )
        fig.add_trace(
            go.Scatter(
                x=branches[0].real,
                y=branches[0].imag,
                mode="markers",
                name="k = 0 (Open-Loop Poles)",
                marker=dict(symbol="x", size=10, color="#F8FAFC"),
                hoverinfo="skip",
            )
        )
    else:
        fig = px.scatter(
            df,
            x="Real",
            y="Imaginary",
            color="Gain",
            hover_data=["Gain"],
            color_continuous_scale="Tealgrn",
        )

    fig.add_vline(x=0, line=dict(color="#EF4444", width=1.5, dash="dash"))
    apply_cyber_theme(fig, title=t_dict["rl_title"], height=460)
    fig.update_xaxes(title_text=t_dict["real_axis"])
    fig.update_yaxes(title_text=t_dict["imag_axis"])
    return fig


def create_nyquist_figure(positive: np.ndarray, negative: np.ndarray, lang: str = "en") -> go.Figure:
    """Builds a dark cyber themed Nyquist frequency response plot."""
    t_dict = TRANSLATIONS[lang]
    fig = go.Figure()
    fig.add_scatter(
        x=positive.real, y=positive.imag, mode="lines",
        name=t_dict["nyq_pos"], line=dict(color="#00D2FF", width=2.4), connectgaps=False,
    )
    fig.add_scatter(
        x=negative.real, y=negative.imag, mode="lines",
        name=t_dict["nyq_neg"], line=dict(color="#64748B", width=1.8, dash="dot"), connectgaps=False,
    )
    fig.add_scatter(
        x=[-1], y=[0], mode="markers", name=t_dict["nyq_crit"],
        marker=dict(symbol="cross", size=12, color="#EF4444", line=dict(width=2)),
    )
    apply_cyber_theme(fig, title=t_dict["nyq_title"], height=480)
    fig.update_xaxes(title_text=t_dict["nyq_real"])
    fig.update_yaxes(title_text=t_dict["nyq_imag"], scaleanchor="x")
    return fig


def create_saturation_figures(
    tt: np.ndarray,
    y_no_aw: np.ndarray,
    i_no_aw: np.ndarray,
    y_aw: np.ndarray,
    i_aw: np.ndarray,
    lang: str = "en",
):
    """Builds dark cyber themed output and integrator state figures for saturation analysis."""
    t_dict = TRANSLATIONS[lang]
    fig_out = go.Figure()
    fig_out.add_scatter(
        x=tt, y=y_no_aw, name=t_dict["sat_without_aw"],
        line=dict(color="#F59E0B", width=2.2, dash="dot"),
    )
    fig_out.add_scatter(
        x=tt, y=y_aw, name=t_dict["sat_with_aw"],
        line=dict(color="#00D2FF", width=2.8),
    )
    fig_out.add_hline(y=1.0, line=dict(color="#10B981", width=1.5, dash="dash"))
    apply_cyber_theme(fig_out, title=t_dict["sat_out_title"], height=400, hovermode="x unified")
    fig_out.update_xaxes(title_text=t_dict["time_axis"])
    fig_out.update_yaxes(title_text=t_dict["sat_y_label"])

    fig_int = go.Figure()
    fig_int.add_scatter(
        x=tt, y=i_no_aw, name=t_dict["sat_without_aw"],
        line=dict(color="#F59E0B", width=2.2, dash="dot"),
    )
    fig_int.add_scatter(
        x=tt, y=i_aw, name=t_dict["sat_with_aw"],
        line=dict(color="#10B981", width=2.8),
    )
    apply_cyber_theme(fig_int, title=t_dict["sat_int_title"], height=380, hovermode="x unified")
    fig_int.update_xaxes(title_text=t_dict["time_axis"])
    fig_int.update_yaxes(title_text=t_dict["sat_int_label"])
    return fig_out, fig_int
