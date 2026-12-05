<div align="center">

# Precision Control Systems & PID Simulator

**Real-time LTI control systems analysis, PID auto-tuning, and actuator saturation lab — built with Python, SciPy & Streamlit.**

[![CI](https://github.com/DanoV1m/pid-control-simulator/actions/workflows/control-tests.yml/badge.svg)](https://github.com/DanoV1m/pid-control-simulator/actions/workflows/control-tests.yml)
[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.14-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![SciPy](https://img.shields.io/badge/SciPy-Control%20Engine-8CAAE6?logo=scipy&logoColor=white)](https://scipy.org/)
[![Streamlit](https://img.shields.io/badge/Live%20App-Streamlit-00D2FF?logo=streamlit&logoColor=white)](https://idan-pid-simulator.streamlit.app/)
[![License: MIT](https://img.shields.io/badge/License-MIT-10B981.svg)](LICENSE)

[Launch Live Simulator](https://idan-pid-simulator.streamlit.app/) · [Validation & Scope](docs/VALIDATION.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

</div>

---

## Core Capabilities

| Domain | Engineering Capabilities |
| :--- | :--- |
| **Time Domain** | Closed-loop & open-loop step response, BIBO stability classification, $t_r$, $t_s$ ($\pm 2\%$ around $y_{ss}$), $M_p\%$, $e_{ss}$ (including negative DC-gain plants) |
| **Auto-Tuning** | One-click **IMC (Smooth / Fast)** step-response tuning and **Ziegler-Nichols** frequency-domain tuning |
| **Frequency Domain** | Bode magnitude/phase plots with adaptive frequency bounds, Gain Margin (GM) & Phase Margin (PM), and Nyquist sampling |
| **$s$-Plane & Locus** | Complex pole-zero map ($\zeta = 0.707$ lines, LHP/RHP regions), eigenvalue damping table, and **connected Root Locus** branches |
| **Nonlinear Lab** | Discrete ZOH state-space **Actuator Saturation & Anti-Windup** for any proper plant $G(s)$ or a 1st-order benchmark |
| **Export & i18n** | One-click **CSV**, **MATLAB (`.m`)**, and **Python (`scipy`)** script export · Full **English & עברית (RTL)** interface |

---

## Closed-Loop Architecture

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#111827', 'primaryTextColor': '#F8FAFC', 'primaryBorderColor': '#00D2FF', 'lineColor': '#38BDF8', 'secondaryColor': '#0F172A', 'tertiaryColor': '#1E293B'}}}%%
graph LR
    R["r(t) Reference"] --> Sum((+ / -))
    Sum -->|"e(t)"| C["PID C(s)"]
    C -->|"u(t)"| G["Plant G(s)"]
    G --> Y["y(t) Output"]
    Y -->|"-1 Unity Feedback"| Sum
```

<details>
<summary><strong>Mathematical Formulation & Repository Structure</strong></summary>

* **Plant Transfer Function:**
  $$G(s) = \frac{N(s)}{D(s)} = \frac{b_m s^m + \dots + b_1 s + b_0}{a_n s^n + \dots + a_1 s + a_0} \quad (m \le n)$$
* **PID Compensator (with automatic first-order derivative filter $\tau_f$ for biproper plants):**
  $$C(s) = K_p + \frac{K_i}{s} + \frac{K_d s}{\tau_f s + 1}$$
* **Closed-Loop Transfer Function:**
  $$T(s) = \frac{Y(s)}{R(s)} = \frac{C(s)G(s)}{1 + C(s)G(s)}$$

```text
pid-control-simulator/
├── app.py                  # Streamlit entry point & @st.cache_data orchestration
├── pid_simulator/          # Core package (engine, plots, components, styles, i18n)
├── tests/                  # Unified test suite (unit/, ui/, browser/)
├── docs/VALIDATION.md      # Numerical assumptions & verification boundaries
├── SECURITY.md             # Security policy & input bounds
└── CONTRIBUTING.md         # Local setup & CI quality gates
```

</details>

---

## Quick Start

```bash
git clone https://github.com/DanoV1m/pid-control-simulator.git
cd pid-control-simulator
pip install -r requirements.txt
streamlit run app.py
```

<details>
<summary><strong>Running Tests & Quality Checks</strong></summary>

```bash
python -m unittest discover -s tests/unit -v
python -m unittest discover -s tests/ui -v
ruff check --select E4,E7,E9,F app.py pid_simulator tests
```

</details>

---

<div align="center">
<sub>Built by <strong>Idan Vimenetz</strong> — B.Sc. Student in Electrical & Electronics Engineering</sub>
</div>
