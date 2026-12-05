# Security Policy

## Supported Versions

Only the latest state of the `main` branch and its pinned Python 3.11 / 3.14 dependency snapshot are actively maintained.

## Reporting a Vulnerability

If you discover a security issue (such as HTML/SVG injection, unsafe input handling, dependency vulnerabilities, or misconfigured server defaults):

1. **Do not** open a public issue with exploit details.
2. Report the finding privately via GitHub Security Advisories or by contacting the repository maintainer directly.
3. Include reproduction steps, affected file paths, and potential impact.

## Security Design Notes

- Custom UI markup uses `st.html` with static templates and formatted numerical outputs only; raw user text is never interpolated into HTML.
- Polynomial input degree is bounded (`MAX_POLY_DEGREE = 20`) to prevent excessive CPU/memory consumption during root-finding.
- Default Streamlit CORS and XSRF protections remain enabled across all configurations.
