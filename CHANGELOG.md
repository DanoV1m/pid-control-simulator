# Changelog

All notable changes to this project are documented in this file.

## [2.2.0] - 2026-12-05
### Added
- **PID Auto-Tuning Engine (`auto_tune_pid`):** IMC (Smooth / Fast) step-response identification and Ziegler-Nichols frequency-domain tuning in the sidebar.
- **Generalized Saturation & Anti-Windup (`simulate_general_saturated_pid`):** State-space ZOH discrete simulation supporting arbitrary proper LTI plants in addition to the 1st-order benchmark.
- **Connected Root Locus Branches:** Optimal branch-tracking assignment (`sort_root_locus_branches`) for smooth continuous root locus curves.
- **Reproducible Code Export:** One-click MATLAB (`.m`) and Python (`scipy`) script downloads alongside CSV telemetry.
- **Open Source Governance:** Added `CONTRIBUTING.md`, `CHANGELOG.md`, and GitHub Issue/PR templates.

## [2.1.0] - 2026-12-05
### Added
- Modular package structure (`pid_simulator/` and unified `tests/unit`, `tests/ui`, `tests/browser`).
- `LICENSE` (MIT) and `SECURITY.md`.
- Complete bilingual EN/HE translation parity (120 keys) with RTL layout support and unified Dark Cyber Plotly styling across all 7 tabs.
- `@st.cache_data` caching for LTI, Root Locus, Nyquist, and Saturation pipelines.
- CI enforcement on `main` with `ruff`, `coverage >= 85%`, and `pip-audit`.

### Fixed
- Removed `--server.enableCORS false --server.enableXsrfProtection false` from `.devcontainer/devcontainer.json`.
- Fixed `calculate_step_metrics` for negative DC-gain systems ($y_{ss} \le 0$).
- Aligned step-response $\pm 2\%$ settling band with actual $y_{ss}$.
- Added first-order derivative filter ($\tau_f = 0.05\text{ s}$) for biproper plants when $K_d > 0$.
- Expanded `calculate_frequency_margins` frequency bounds dynamically.
- Bounded polynomial input degree (`MAX_POLY_DEGREE = 20`) to prevent algorithmic DoS.

## [2.0.0] - 2026-11-20
### Added
- Glassmorphism Dark UI, `st.html` rendering, Root Locus, Nyquist, Saturation/Anti-windup tabs, AppTest, and Playwright browser checks.
