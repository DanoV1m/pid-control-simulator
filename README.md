# Precision Control Systems & PID Simulator

[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.14-blue.svg)](https://www.python.org/)
[![SciPy](https://img.shields.io/badge/SciPy-Control%20Systems-orange.svg)](https://scipy.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Live%20App-00D2FF.svg)](https://idan-pid-simulator.streamlit.app/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A modular, engineering-grade web dashboard for analyzing Linear Time-Invariant (LTI) systems and tuning **Closed-Loop PID Controllers** in real time across the time domain, frequency domain, complex $s$-plane, and actuator saturation regimes.

**[Launch Live Interactive Simulator](https://idan-pid-simulator.streamlit.app/)**

---

## System Architecture & Repository Structure

The simulator models a unity negative-feedback closed-loop architecture where a configurable PID compensator $C(s)$ regulates an arbitrary proper continuous-time plant $G(s)$:

```mermaid
graph LR
    R["Reference Input r(t)"] --> Sum((+ / -))
    Sum -->|"Error e(t)"| C["PID Controller C(s)"]
    C -->|"Control u(t)"| G["Plant Dynamics G(s)"]
    G --> Y["Output y(t)"]
    Y -->|"Unity Negative Feedback"| Sum
```

```text
pid-control-simulator/
├── app.py                  # Streamlit entry point & cached orchestration
├── pid_simulator/          # Core package
│   ├── engine.py           # Pure SciPy/NumPy LTI, margins, auto-tuning & ZOH engine
│   ├── plots.py            # Unified Dark Cyber Plotly visualizations
│   ├── components.py       # Glassmorphic KPI cards & LaTeX equation cards
│   ├── styles.py           # CSS theme, RTL rules & SVG block diagram
│   └── i18n.py             # Complete English / Hebrew (עברית) dictionaries & presets
├── tests/
│   ├── unit/               # Analytical & numerical regression suite
│   ├── ui/                 # Streamlit AppTest UI & i18n parity tests
│   └── browser/            # Playwright Chromium DOM tests (1440px & 390px)
├── docs/VALIDATION.md      # Numerical assumptions, scope & verification notes
├── SECURITY.md             # Vulnerability reporting & security design notes
└── CONTRIBUTING.md         # Local setup & CI quality gates
```

### Mathematical Formulation
* **Plant Transfer Function:**
  $$G(s) = \frac{N(s)}{D(s)} = \frac{b_m s^m + \dots + b_1 s + b_0}{a_n s^n + \dots + a_1 s + a_0} \quad (m \le n)$$
* **PID Controller (with automatic first-order derivative filter $\tau_f$ for biproper plants):**
  $$C(s) = K_p + \frac{K_i}{s} + \frac{K_d s}{\tau_f s + 1}$$
* **Closed-Loop Transfer Function:**
  $$T(s) = \frac{Y(s)}{R(s)} = \frac{C(s)G(s)}{1 + C(s)G(s)}$$

---

## Key Engineering Features

* **PID Auto-Tuning Engine:** One-click **IMC (Smooth / Fast)** step-response tuning and **Ziegler-Nichols** frequency-domain tuning directly from the control desk.
* **Glassmorphic Closed-Loop Performance Metrics:** Real-time BIBO stability radar, Rise Time ($t_r$), Settling Time ($t_s$, $\pm 2\%$ around $y_{ss}$), Peak Overshoot ($M_p\%$), and Steady-State Error ($e_{ss}$), including negative DC-gain plants.
* **7-Tab Domain Analysis:**
  1. **Step Response** with dynamic $y_{ss}$ settling band and Open-Loop overlay.
  2. **$s$-Plane Pole-Zero Map** with LHP/RHP regions and $\zeta = 0.707$ damping lines.
  3. **Bode Plot & Stability Margins** with adaptive frequency bounds for GM & PM.
  4. **Closed-Loop Pole Telemetry** ($\omega_n$, $\zeta$, dynamic mode decomposition).
  5. **Connected Root Locus** using optimal branch-tracking assignment.
  6. **Nyquist Diagram** (sampled positive/negative frequency response).
  7. **Actuator Saturation & Anti-Windup** via discrete ZOH state-space simulation for **both** the selected plant $G(s)$ and a 1st-order benchmark.
* **Full Bilingual Support (English & עברית):** 100% translated UI, plots, and tables with RTL support.
* **Reproducible Export:** One-click **CSV**, **MATLAB (`.m`)**, and **Python (`scipy`)** script downloads.

---

## Running Locally

Use Python 3.11 or 3.14 in a clean virtual environment:

```bash
git clone https://github.com/DanoV1m/pid-control-simulator.git
cd pid-control-simulator
pip install -r requirements.txt
streamlit run app.py
```

Run the test suite:

```bash
python -m unittest discover -s tests/unit -v
python -m unittest discover -s tests/ui -v
```

---

**Author:** Idan Vimenetz — B.Sc. Student in Electrical & Electronics Engineering
