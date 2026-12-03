"""Generate a deterministic no-login preview from the maintained control engine."""

from pathlib import Path
import sys

import numpy as np
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from control_engine import calculate_step_metrics, compute_closed_loop_tf, dc_gain


def cases():
    time = np.linspace(0, 16, 1601)
    result = {}
    for name, kp, ki in (('P', 1, 0), ('PI', 1, .75)):
        num, den, _, _ = compute_closed_loop_tf(
            np.array([1.]), np.array([1., 1.]), kp, ki, 0
        )
        system = signal.TransferFunction(num, den)
        _, output = signal.step(system, T=time)
        result[name] = (output, calculate_step_metrics(
            time, output, system.poles, final_value=dc_gain(num, den)
        ))
    return time, result


def svg(time, result):
    x = lambda t: 74 + t / 16 * 578
    y = lambda v: 320 - v / 1.1 * 222
    points = lambda values: ' '.join(f'{x(t):.2f},{y(v):.2f}' for t, v in zip(time[::8], values[::8]))
    marks = ''.join(f'<path d="M74,{y(v):.2f}H652" stroke="#cbd5e1"/><text x="61" y="{y(v)+4:.2f}" text-anchor="end">{v:.2f}</text>' for v in (0., .25, .5, .75, 1.))
    ticks = ''.join(f'<path d="M{x(t):.2f},320v5" stroke="#475569"/><text x="{x(t):.2f}" y="345" text-anchor="middle">{t}</text>' for t in (0, 4, 8, 12, 16))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 436" role="img" aria-labelledby="title" aria-describedby="description">
<title id="title">PID Control Simulator: P versus PI step response</title>
<desc id="description">The proportional-only response levels off at 0.50. The proportional-integral response approaches the unit setpoint. Both traces use the same simulated first-order plant.</desc>
<style>text{{font:15px system-ui,sans-serif;fill:#0f172a}}.title{{font-size:25px;font-weight:700}}.muted{{fill:#334155}}</style>
<rect width="720" height="436" rx="16" fill="#f1f5f9"/>
<text x="28" y="43" class="title">Why integral action matters</text>
<text x="28" y="70" class="muted">Unit-step response · same first-order plant · unity feedback</text>
<text x="74" y="101">Output y(t)</text>
{marks}
<path d="M74,107V320H652" stroke="#475569" fill="none"/>
<path d="M74,{y(1):.2f}H652" stroke="#334155" stroke-dasharray="2 5" fill="none"/>
<polyline points="{points(result['P'][0])}" fill="none" stroke="#9a3412" stroke-width="3" stroke-dasharray="7 4"/>
<polyline points="{points(result['PI'][0])}" fill="none" stroke="#075985" stroke-width="3"/>
{ticks}
<text x="364" y="373" text-anchor="middle">Time (s)</text>
<path d="M144,402h28" stroke="#9a3412" stroke-width="3" stroke-dasharray="7 4"/><text x="178" y="407">P only</text>
<path d="M296,402h28" stroke="#075985" stroke-width="3"/><text x="330" y="407">PI control</text>
<path d="M468,402h28" stroke="#334155" stroke-dasharray="2 5"/><text x="502" y="407">Setpoint</text>
</svg>
"""


if __name__ == '__main__':
    t, result = cases()
    for name, (_, metrics) in result.items():
        print(f"{name}: final={metrics['steady_state']:.2f}, error={metrics['ess']:.2f}, settling={metrics['settling_time']:.2f}s")
    if '--write-chart' in sys.argv[1:]:
        (ROOT / 'docs/assets/pid-step-demo.svg').write_text(svg(t, result), encoding='utf-8', newline='\n')
