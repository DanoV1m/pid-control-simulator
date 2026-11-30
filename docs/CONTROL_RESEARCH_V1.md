# Control Systems Research Laboratory — V1 development candidate

Baseline fcae6321415a04e0acb24cb2d3374e0fac8bf9ef. Branch upgrade/control-research-v1. Not a release.

Independent opt-in filtered PID experiment: C=Kp+Ki/s+Kd*s/(1+tau*s). Existing ideal-PID plots unchanged. Unity negative feedback provides S,T,CS,GS; no automatic pole-zero cancellation. Unreduced characteristic roots are conservative when the specified model contains nonminimal states. Near-axis roots are indeterminate. Singular direct feedthrough rejected. Real finite proper rational functions, maximum represented polynomial order 12. Conditioning limitations remain. Sampled maximum sensitivity is not an exact H-infinity norm or robust stability certificate. Exact Nyquist winding and margins remain future work; the separate saturated PID experiment uses a different model.

Prepared local engine passed 15 tests; this integrated branch must pass its own CI. Tests compare analytic step response, state-space eigenvalues, direct complex algebra, input contracts and cancellation cases. Run python -m unittest discover -s tests -v. Existing Python 3.11/3.14 UI and browser suites remain. Full localization and more research controls are outstanding.

Safety: owner reviewed Streamlit branch assignments, Vercel/Netlify/CircleCI dashboards and repository webhooks/apps. Existing Streamlit hook retained. No app attached to this new branch was identified in inspected accounts. GitHub Pages off; existing workflow tests only. No change to main, production, legacy, hosting, or permissions. No release or PR created.

## V2 research expansion
Run 46305653895 verified the V1 commit on Python 3.11/3.14 (28 numerical, 3 UI per version and 1 Chromium test). New polynomial candidate calculation uses N(s)N(-s)-D(s)D(-s) at s=jw and the odd terms of N(s)D(-s) to find positive finite gain/phase crossovers outside the old sampled grid. Residual checks reject singular and inaccurate candidates; repeated/ill-conditioned roots, DC and infinity remain limitations. A common gain-scale sweep retains unreduced characteristic roots and identifies near-axis cases. It is not full Nyquist winding or independent uncertainty analysis. Seven new regressions require fresh CI.

## V3 — Nyquist research diagnostic
V2 run 46306306578 passed both Python versions (35 numerical, 3 UI each, 1 Chromium). The new finite CCW RHP contour compares winding of 1+L at two sampling resolutions against Z-P from unreduced polynomial roots. Axis/near-axis roots, large scales, near-critical points and inconsistent counts are indeterminate. No indentation, formal certification or exact numerical winding for arbitrary rational systems is claimed. Seven regression cases include stabilized unstable plants, unstable closed loops and integrators. Current revision requires fresh CI.

## V4 — filtered-controller root locus
V3 commit 25126c5 passed run 46385568112: 42 numerical tests and 3 UI checks per Python version, plus Chromium. V4 samples unreduced Dg*Dc+k*Ng*Nc at 101 gains from 0 to 10. Minimum-distance assignment is a visualization aid, not analytic branch continuation; repeated roots and between-sample singularities can be missed. Unavailable sampled gains produce NaN gaps. Seven regression methods cover analytic first/second order, polynomial residual, singular gap, static systems, hidden modes and invalid inputs. Fresh CI required.
