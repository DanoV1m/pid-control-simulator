# Engineering Agent Standard v1.0

## Scope and change control
- These instructions apply throughout this repository; read any more-specific AGENTS.md before editing its subtree. Follow explicit owner authorization and higher-priority instructions.
- Read README, relevant engineering docs, existing tests and CI before changing code. Identify the base commit, affected files, assumptions and risks; make the smallest justified change.
- Work only on an explicitly approved development branch. Never change the default or production branch, merge, enable auto-merge, release, deploy, publish, change access, connect services, or edit another repository without separate explicit owner approval.
- Before creating a branch, pushing or opening a PR, inspect workflow triggers, deployment configuration and known hosting integrations. If a connected host's branch/preview policy is unknown or an unintended deployment is possible, stop and report the blocker; do not alter deployment settings.
- Never commit credentials, private data, local configuration, or generated secrets. Use synthetic fixtures and least privilege. Do not run unreviewed scripts or weaken security or tests to obtain a passing result.
- Preserve existing licenses, attribution, documented limitations, and verified historical results. Do not invent performance measurements, hardware validation, academic credentials, or test outcomes.

## Quality gate
- Validate equations, units, assumptions, ranges, boundary conditions and numerical tolerances wherever applicable. Add focused regression tests for changed behavior; preserve backward compatibility unless approved.
- Run the relevant commands below and the repository's CI-equivalent checks. Distinguish passed, failed, skipped and not run; record actual commands and environment. Never claim success from inspection alone.
- Inspect the final diff for scope, secrets, unintended generated files, documentation accuracy and deployment risk. Use a draft PR for owner review, with base/head SHA, summary, validation evidence, known limitations and rollback instructions. Do not merge it.
- Do not treat this file as a security enforcement mechanism: branch rules, CI and deployment controls remain independent.

## PID control simulator guidance
- Educational continuous-time LTI feedback simulator; read README.md and docs/VALIDATION.md. Keep the numerical engine (control_engine.py) independent from the Streamlit UI (app.py).
- Preserve units, negative-feedback convention, transfer-function properness and coefficient ordering, PID derivative realizability and documented assumptions. Validate poles, BIBO versus internal stability, gain/phase margins, finite-horizon step metrics, saturation and integrator behavior. Use analytic reference plants, explicit tolerances and numerical edge cases (zero gains, repeated/near-axis poles, unstable or marginal models, non-finite inputs). Do not claim hardware validation or general nonlinear guarantees.
- Keep plots and exports consistent with engine outputs; preserve Hebrew/English and label undefined or unreliable metrics rather than fabricating numbers. Validate HTML/SVG rendering and local browser behavior.
- Use clean Python 3.11 and 3.14 environments with the pinned requirements. Run `python -m pip check`, `python -m unittest discover -s tests -v`, `python -m py_compile app.py control_engine.py`, and `python -m unittest discover -s ui_tests -v`. For browser checks use the exact Playwright setup and local Streamlit server commands in .github/workflows/control-tests.yml, then `python -m unittest discover -s browser_tests -v`.
- Existing Streamlit apps track specific branches. Confirm the proposed branch is not connected to any app before pushing or opening a PR. Never modify production, legacy, backup or any parallel research/review branch or change app settings without separate authorization.
