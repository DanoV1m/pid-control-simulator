# Contributing to Precision Control Systems & PID Simulator

Thank you for your interest in contributing! This project follows a modular architecture separating the mathematical engine (`pid_simulator/engine.py`) from the Streamlit UI (`app.py`, `pid_simulator/`).

## Local Development Setup

```bash
git clone https://github.com/DanoV1m/pid-control-simulator.git
cd pid-control-simulator
python -m venv .venv
source .venv/bin/activate  # On Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Running Checks & Tests

Before opening a pull request, verify:

```bash
# 1. Unit & numerical regression tests
python -m unittest discover -s tests/unit -v

# 2. Streamlit UI regression tests
python -m unittest discover -s tests/ui -v

# 3. Code style & lint
ruff check app.py pid_simulator tests

# 4. Coverage (minimum 85% on engine)
coverage run --source=pid_simulator.engine -m unittest discover -s tests/unit -v
coverage report --fail-under=85 -m
```

## Pull Request Guidelines

- Keep `pid_simulator/engine.py` free of Streamlit UI imports so numerical tests remain fast and independent.
- Add unit tests in `tests/unit/` for any new mathematical function or edge case.
- Keep `pid_simulator/i18n.py` keys synchronized (`en` and `he`).
- Update `docs/VALIDATION.md` if numerical assumptions or model boundaries change.
