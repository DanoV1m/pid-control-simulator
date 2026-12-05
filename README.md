# Precision Control Systems & PID Simulator

[CI](https://www.google.com/search?q=https://github.com/DanoV1m/pid-control-simulator/actions/workflows/control-tests.yml)
[](https://www.python.org/)
[](https://scipy.org/)
[Streamlit](https://www.google.com/search?q=https://idan-pid-simulator.streamlit.app/)
[License: MIT](https://www.google.com/search?q=LICENSE)

Real-time LTI control systems analysis, PID auto-tuning, and actuator saturation lab — built with Python, SciPy & Streamlit.

**[Launch Live Simulator](https://www.google.com/search?q=https://idan-pid-simulator.streamlit.app/)** · [Validation \& Scope](https://www.google.com/search?q=docs/VALIDATION.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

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
%%{init: {'theme': 'dark'}}%%
graph LR
    R["r(t) Reference"] --> Sum((+ / -))
    Sum -->|"e(t)"| C["PID C(s)"]
    C -->|"u(t)"| G["Plant G(s)"]
    G --> Y["y(t) Output"]
    Y -->|"-1 Unity Feedback"| Sum
```

### Mathematical Formulation

* **Plant Transfer Function:**
  $$G(s) = \frac{N(s)}{D(s)} = \frac{b_m s^m + \dots + b_1 s + b_0}{a_n s^n + \dots + a_1 s + a_0} \quad (m \le n)$$
* **PID Compensator (with automatic first-order derivative filter $\tau_f$ for biproper plants):**
  $$C(s) = K_p + \frac{K_i}{s} + \frac{K_d s}{\tau_f s + 1}$$
* **Closed-Loop Transfer Function:**
  $$T(s) = \frac{Y(s)}{R(s)} = \frac{C(s)G(s)}{1 + C(s)G(s)}$$

---

## Repository Structure

```text
pid-control-simulator/
├── app.py                  # Streamlit entry point & @st.cache_data orchestration
├── pid_simulator/          # Core package (engine, plots, components, styles, i18n)
├── tests/                  # Unified test suite (unit/, ui/, browser/)
├── docs/VALIDATION.md      # Numerical assumptions & verification boundaries
├── SECURITY.md             # Security policy & input bounds
└── CONTRIBUTING.md         # Local setup & CI quality gates
```

---

## Quick Start

```bash
git clone https://github.com/DanoV1m/pid-control-simulator.git
cd pid-control-simulator
pip install -r requirements.txt
streamlit run app.py
```

### Running Tests & Quality Checks

```bash
python -m unittest discover -s tests/unit -v
python -m unittest discover -s tests/ui -v
ruff check --select E4,E7,E9,F app.py pid_simulator tests
```

---

**Author:** Idan Vimenetz — B.Sc. Student in Electrical & Electronics Engineering