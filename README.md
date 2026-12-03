# Precision Control Systems & PID Simulator

[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.14-blue.svg)](https://www.python.org/)
[![SciPy](https://img.shields.io/badge/SciPy-Control%20Systems-orange.svg)](https://scipy.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Local%20App-00D2FF.svg)](#running-locally)

A browser-based workbench for linear control systems. Enter a plant transfer function, choose PID gains, and compare step response, poles and frequency response.

**[See the example without an account](#demo-no-sign-in)** · [Run the interactive simulator locally](#running-locally) · [Numerical validation](docs/VALIDATION.md)

The [hosted Streamlit instance](https://idan-pid-simulator.streamlit.app/) can redirect signed-out visitors to authentication. If that happens, the example below is available directly on GitHub. Local mode does not require a Streamlit account.

## Demo (no sign-in)

**Question:** What changes when you add integral action to a proportional controller?

<img src="docs/assets/pid-step-demo.svg" alt="The simulated P response levels off at 0.50; the PI response approaches the unit setpoint." width="720">

The simulator compares two controllers on the same first-order plant, `G(s) = 1/(s + 1)`, with unity feedback and a unit step:

| Controller | Gains (Kp, Ki, Kd) | Final output | Steady-state error | 2% settling time |
| --- | --- | ---: | ---: | ---: |
| P | 1, 0, 0 | 0.50 | 0.50 | 1.96 s |
| PI | 1, 0.75, 0 | 1.00 | 0.00 | 6.45 s |

The P case settles faster **around its own final output**, but it never reaches the setpoint. The PI case reaches the setpoint asymptotically and settles later. The proportional gain is held constant, so this comparison shows the effect of adding integral action for this particular plant and gain. This uses an ideal linear plant with no actuator saturation or measurement noise. It is not a hardware result.

To try it in the simulator, set the plant numerator to `1` and the denominator to `1, 1`, then enter each set of gains. To reproduce the reference numbers using the same calculation engine and a fixed 10 ms sample grid, run `python scripts/portfolio_demo.py` after installing the project requirements. Add `--write-chart` to regenerate the SVG.

## System Architecture & Control Loop

The simulator models a classic unity negative-feedback closed-loop architecture where a configurable PID compensator $C(s)$ regulates an arbitrary continuous-time physical plant $G(s)$:

```mermaid
graph LR
    R["Reference Input r(t)"] --> Sum((+ / -))
    Sum -->|"Error e(t)"| C["PID Controller C(s)"]
    C -->|"Control u(t)"| G["Plant Dynamics G(s)"]
    G --> Y["Output y(t)"]
    Y -->|"Unity Negative Feedback"| Sum
```

### Mathematical Formulation
* **Plant Transfer Function:**
  $$G(s) = \frac{N(s)}{D(s)} = \frac{b_m s^m + \dots + b_1 s + b_0}{a_n s^n + \dots + a_1 s + a_0} \quad (m \le n)$$
* **PID Controller:**
  $$C(s) = K_p + \frac{K_i}{s} + K_d s = \frac{K_d s^2 + K_p s + K_i}{s}$$
* **Compensated Open-Loop Transfer Function:**
  $$L(s) = C(s)G(s)$$
* **Closed-Loop Transfer Function:**
  $$T(s) = \frac{Y(s)}{R(s)} = \frac{L(s)}{1 + L(s)}$$

---

## Key Engineering Features

* **Dark dashboard:** Sleek dark dashboard (`#0A0E17` obsidian base) engineered with modern typography (`Inter` for UI clarity and `JetBrains Mono` for numeric precision).
* **Closed-loop performance metrics:** Responsive KPI cards with dynamic status badges:
  * **BIBO Stability:** Dynamic indicator with pulsing live radar (Stable / Unstable).
  * **Rise Time ($t_r$, 10%–90%):** Monospace precision readout of transient response speed.
  * **Settling Time ($t_s$, $\pm 2\%$):** Tolerance envelope settling duration.
  * **Peak Overshoot ($M_p\%$):** Adaptive threshold color tags (Optimal $\le 5\%$, Moderate $\le 20\%$, High $> 20\%$).
  * **Steady-State Error ($e_{ss}$):** Asymptotic tracking fidelity $|r(t) - y(\infty)|$.
* **Interactive $s$-plane pole-zero plot:** Complex plane with shaded Left-Half Plane (LHP, stable) vs. Right-Half Plane (RHP, unstable) regions, critical stability threshold ($\sigma = 0$), and constant damping ratio ($\zeta$) radial lines.
* **Bode Plot & Stability Margins:** Dual-subplot magnitude (dB) and phase (deg) frequency analysis with Gain Margin (GM) and Phase Margin (PM) crosshair annotations.
* **Closed-loop pole details:** Real-time decomposition of closed-loop eigenvalues with natural frequency ($\omega_n$), damping ratio ($\zeta$), and transient mode classification.
* **Bilingual Support (English & עברית):** Instant toggle between English and Hebrew across all parameters, plots, and metrics.
* **CSV export for further analysis:** One-click dataset export containing high-resolution time, open-loop response, closed-loop response, and tracking error vectors.

---

## Running Locally

Use Python 3.11 or 3.14 in a clean virtual environment. The application requirements pin the Linux CI-tested package versions; other Python versions are not supported by this snapshot.

```bash
git clone https://github.com/DanoV1m/pid-control-simulator.git
cd pid-control-simulator
pip install -r requirements.txt
streamlit run app.py
```

---

**Author:** Idan Vimenetz — B.Sc. Student in Electrical & Electronics Engineering
