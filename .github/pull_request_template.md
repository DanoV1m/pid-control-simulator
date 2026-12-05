## Summary
Describe the changes and engineering motivation.

## Checklist
- [ ] `python -m unittest discover -s tests/unit -v` passes
- [ ] `python -m unittest discover -s tests/ui -v` passes
- [ ] `ruff check app.py pid_simulator tests` passes
- [ ] `pid_simulator/i18n.py` keeps `en` and `he` keys in parity (if UI text changed)
- [ ] `docs/VALIDATION.md` updated (if mathematical assumptions changed)
