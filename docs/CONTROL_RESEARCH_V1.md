# Control Systems Research Laboratory — V1 development candidate

Baseline fcae6321415a04e0acb24cb2d3374e0fac8bf9ef. Branch upgrade/control-research-v1. Not a release.

Independent opt-in filtered PID experiment: C=Kp+Ki/s+Kd*s/(1+tau*s). Existing ideal-PID plots unchanged. Unity negative feedback provides S,T,CS,GS; no automatic pole-zero cancellation. Unreduced characteristic roots are conservative when the specified model contains nonminimal states. Near-axis roots are indeterminate. Singular direct feedthrough rejected. Real finite proper rational functions, maximum represented polynomial order 12. Conditioning limitations remain. Sampled maximum sensitivity is not an exact H-infinity norm or robust stability certificate. Exact Nyquist winding and margins remain future work; the separate saturated PID experiment uses a different model.

Prepared local engine passed 15 tests; this integrated branch must pass its own CI. Tests compare analytic step response, state-space eigenvalues, direct complex algebra, input contracts and cancellation cases. Run python -m unittest discover -s tests -v. Existing Python 3.11/3.14 UI and browser suites remain. Full localization and more research controls are outstanding.

Safety: owner reviewed Streamlit branch assignments, Vercel/Netlify/CircleCI dashboards and repository webhooks/apps. Existing Streamlit hook retained. No app attached to this new branch was identified in inspected accounts. GitHub Pages off; existing workflow tests only. No change to main, production, legacy, hosting, or permissions. No release or PR created.
