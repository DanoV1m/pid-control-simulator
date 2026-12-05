import base64
import streamlit as st

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Heebo:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    color: #E2E8F0;
    -webkit-font-smoothing: antialiased;
}

.stApp {
    background-color: #0A0E17 !important;
    background-image:
        radial-gradient(circle at 15% 10%, rgba(0, 210, 255, 0.05) 0%, transparent 45%),
        radial-gradient(circle at 85% 15%, rgba(99, 102, 241, 0.05) 0%, transparent 45%),
        radial-gradient(circle at 50% 90%, rgba(16, 185, 129, 0.03) 0%, transparent 50%) !important;
    background-attachment: fixed !important;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(13, 19, 33, 0.96) 0%, rgba(10, 14, 23, 0.98) 100%) !important;
    border-right: 1px solid rgba(255, 255, 255, 0.07) !important;
    backdrop-filter: blur(24px) !important;
    -webkit-backdrop-filter: blur(24px) !important;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {
    color: #F8FAFC !important;
    letter-spacing: 0.04em;
    font-weight: 700;
}

.sidebar-section-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(0, 210, 255, 0.08);
    border: 1px solid rgba(0, 210, 255, 0.25);
    border-radius: 6px;
    padding: 3px 8px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 600;
    color: #00D2FF;
    letter-spacing: 0.06em;
    margin-bottom: 8px;
}

.hero-container {
    background: linear-gradient(135deg, rgba(18, 26, 44, 0.75) 0%, rgba(12, 17, 30, 0.85) 100%);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    padding: 24px 28px;
    margin-bottom: 24px;
    position: relative;
    overflow: hidden;
    box-shadow: 0 12px 36px 0 rgba(0, 0, 0, 0.35);
}

.hero-container::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, #00D2FF, #3B82F6, #10B981, transparent);
}

.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(0, 210, 255, 0.1);
    border: 1px solid rgba(0, 210, 255, 0.3);
    border-radius: 20px;
    padding: 4px 12px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 600;
    color: #00D2FF;
    letter-spacing: 0.08em;
    margin-bottom: 12px;
}

.hero-title {
    font-size: 2.1rem;
    font-weight: 800;
    color: #F8FAFC;
    letter-spacing: -0.03em;
    margin: 0 0 8px 0;
    line-height: 1.2;
}

.hero-subtitle {
    font-size: 0.95rem;
    color: #94A3B8;
    line-height: 1.5;
    margin: 0;
    max-width: 900px;
}

.hero-telemetry-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(16, 185, 129, 0.1);
    border: 1px solid rgba(16, 185, 129, 0.3);
    border-radius: 6px;
    padding: 2px 8px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    color: #10B981;
    font-weight: 600;
    margin-top: 12px;
}

.math-card {
    background: linear-gradient(135deg, rgba(19, 27, 45, 0.65) 0%, rgba(12, 17, 30, 0.8) 100%);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 14px;
    padding: 16px 18px;
    box-shadow: 0 8px 28px rgba(0, 0, 0, 0.3);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
    height: 100%;
}

.math-card:hover {
    border-color: rgba(0, 210, 255, 0.3);
    box-shadow: 0 12px 36px rgba(0, 210, 255, 0.1), 0 8px 24px rgba(0,0,0,0.4);
    transform: translateY(-2px);
}

.math-card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 10px;
    padding-bottom: 8px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.math-card-tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #00D2FF;
}

.math-card-badge {
    background: rgba(255, 255, 255, 0.06);
    border-radius: 4px;
    padding: 2px 6px;
    font-size: 0.7rem;
    color: #94A3B8;
    font-family: 'JetBrains Mono', monospace;
}

[data-testid="stLatex"] {
    direction: ltr !important;
    background: rgba(10, 14, 24, 0.7) !important;
    border: 1px solid rgba(255, 255, 255, 0.06) !important;
    border-radius: 8px !important;
    padding: 12px 8px !important;
    margin: 8px 0 !important;
    overflow-x: auto !important;
}

.metrics-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 180px), 1fr));
    gap: 14px;
    margin: 16px 0 24px 0;
}

.metric-glass-card {
    background: linear-gradient(135deg, rgba(20, 29, 48, 0.65) 0%, rgba(12, 17, 30, 0.8) 100%);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
    padding: 16px 18px;
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
    transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1);
    position: relative;
    overflow: hidden;
}

.metric-glass-card:hover {
    border-color: rgba(0, 210, 255, 0.35);
    box-shadow: 0 10px 32px rgba(0, 210, 255, 0.12), 0 6px 20px rgba(0, 0, 0, 0.4);
    transform: translateY(-2px);
}

.metric-header {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
}

.metric-title {
    font-size: 0.74rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: #94A3B8;
}

.metric-number {
    direction: ltr;
    unicode-bidi: isolate;
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.6rem;
    font-weight: 700;
    color: #F8FAFC;
    letter-spacing: -0.02em;
    line-height: 1.1;
    margin: 4px 0;
}

.metric-subtext {
    font-size: 0.72rem;
    color: #94A3B8;
    margin-top: 4px;
    display: flex;
    align-items: center;
    gap: 4px;
}

.pulse-dot-green {
    width: 8px;
    height: 8px;
    background-color: #10B981;
    border-radius: 50%;
    display: inline-block;
    box-shadow: 0 0 10px #10B981;
    animation: pulseGreen 2s infinite;
}

.pulse-dot-red {
    width: 8px;
    height: 8px;
    background-color: #EF4444;
    border-radius: 50%;
    display: inline-block;
    box-shadow: 0 0 10px #EF4444;
    animation: pulseRed 1.5s infinite;
}

@keyframes pulseGreen {
    0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); }
    70% { transform: scale(1.1); box-shadow: 0 0 0 7px rgba(16, 185, 129, 0); }
    100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
}

@keyframes pulseRed {
    0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.7); }
    70% { transform: scale(1.15); box-shadow: 0 0 0 8px rgba(239, 68, 68, 0); }
    100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(239, 68, 68, 0); }
}

.pill-optimal {
    background: rgba(16, 185, 129, 0.15);
    color: #10B981;
    border: 1px solid rgba(16, 185, 129, 0.35);
    padding: 2px 8px;
    border-radius: 6px;
    font-size: 0.68rem;
    font-weight: 600;
    font-family: 'JetBrains Mono', monospace;
}

.pill-warning {
    background: rgba(245, 158, 11, 0.15);
    color: #F59E0B;
    border: 1px solid rgba(245, 158, 11, 0.35);
    padding: 2px 8px;
    border-radius: 6px;
    font-size: 0.68rem;
    font-weight: 600;
    font-family: 'JetBrains Mono', monospace;
}

.pill-danger {
    background: rgba(239, 68, 68, 0.15);
    color: #EF4444;
    border: 1px solid rgba(239, 68, 68, 0.35);
    padding: 2px 8px;
    border-radius: 6px;
    font-size: 0.68rem;
    font-weight: 600;
    font-family: 'JetBrains Mono', monospace;
}

.pill-info {
    background: rgba(0, 210, 255, 0.12);
    color: #00D2FF;
    border: 1px solid rgba(0, 210, 255, 0.3);
    padding: 2px 8px;
    border-radius: 6px;
    font-size: 0.68rem;
    font-weight: 600;
    font-family: 'JetBrains Mono', monospace;
}

[data-baseweb="tab-list"] {
    gap: 8px;
    background-color: rgba(13, 19, 33, 0.5) !important;
    padding: 6px;
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.06);
}

[data-baseweb="tab"] {
    background-color: transparent !important;
    border-radius: 8px !important;
    color: #94A3B8 !important;
    font-size: 0.88rem !important;
    font-weight: 600 !important;
    padding: 8px 16px !important;
    border: 1px solid transparent !important;
    transition: all 0.2s ease !important;
}

[data-baseweb="tab"]:hover {
    color: #F8FAFC !important;
    background-color: rgba(255, 255, 255, 0.04) !important;
}

[aria-selected="true"] {
    background: linear-gradient(135deg, rgba(0, 210, 255, 0.15) 0%, rgba(59, 130, 246, 0.15) 100%) !important;
    border: 1px solid rgba(0, 210, 255, 0.35) !important;
    color: #00D2FF !important;
}

.block-diagram-container {
    background: linear-gradient(135deg, rgba(16, 23, 40, 0.7) 0%, rgba(10, 14, 25, 0.85) 100%);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 12px;
    padding: 16px 20px;
    margin: 12px 0;
    text-align: center;
    overflow-x: auto;
}

.block-diagram-container .control-loop-image {
    display: block;
    width: 100%;
    min-width: 480px;
    max-width: 740px;
    height: auto;
    margin: 0 auto;
}
</style>
"""

RTL_CSS = """
<style>
html, body, [class*="css"], .hero-container, .hero-title, .hero-subtitle, .metrics-grid, .metric-title, .metric-subtext, .math-card, [data-testid="stMarkdownContainer"], [data-testid="stCaptionContainer"] {
    font-family: 'Heebo', 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif !important;
}
.hero-container, .metrics-grid, .math-card, [data-testid="stMarkdownContainer"], [data-testid="stCaptionContainer"] {
    direction: rtl;
    text-align: right;
}
[data-testid="stPlotlyChart"] {
    direction: ltr;
}
</style>
"""


def render_block_diagram_svg() -> None:
    """Renders a clean SVG control loop block diagram encoded as a safe data URI."""
    svg_code = """
        <svg viewBox="0 0 740 120" width="740" height="120" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <marker id="arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                    <path d="M 0 1 L 8 5 L 0 9 z" fill="#00D2FF"/>
                </marker>
                <marker id="arrow-green" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                    <path d="M 0 1 L 8 5 L 0 9 z" fill="#10B981"/>
                </marker>
            </defs>
            <text x="25" y="45" fill="#94A3B8" font-family="JetBrains Mono" font-size="12" font-weight="600">r(t)</text>
            <path d="M 50 48 L 115 48" stroke="#00D2FF" stroke-width="2" marker-end="url(#arrow)"/>
            <circle cx="130" cy="48" r="14" fill="#111827" stroke="#00D2FF" stroke-width="2"/>
            <text x="126" y="52" fill="#00D2FF" font-family="JetBrains Mono" font-size="14" font-weight="700">+</text>
            <text x="127" y="74" fill="#EF4444" font-family="JetBrains Mono" font-size="14" font-weight="700">−</text>
            <path d="M 144 48 L 205 48" stroke="#00D2FF" stroke-width="2" marker-end="url(#arrow)"/>
            <text x="155" y="38" fill="#94A3B8" font-family="JetBrains Mono" font-size="10">e(t)</text>
            <rect x="210" y="24" width="120" height="48" rx="8" fill="#162035" stroke="#38BDF8" stroke-width="1.5"/>
            <text x="232" y="45" fill="#F8FAFC" font-family="Inter" font-size="11" font-weight="700">PID Controller</text>
            <text x="255" y="60" fill="#00D2FF" font-family="JetBrains Mono" font-size="11">C(s)</text>
            <path d="M 330 48 L 395 48" stroke="#00D2FF" stroke-width="2" marker-end="url(#arrow)"/>
            <text x="345" y="38" fill="#94A3B8" font-family="JetBrains Mono" font-size="10">u(t)</text>
            <rect x="400" y="24" width="130" height="48" rx="8" fill="#162035" stroke="#10B981" stroke-width="1.5"/>
            <text x="430" y="45" fill="#F8FAFC" font-family="Inter" font-size="11" font-weight="700">LTI Plant</text>
            <text x="450" y="60" fill="#10B981" font-family="JetBrains Mono" font-size="11">G(s)</text>
            <path d="M 530 48 L 650 48" stroke="#00D2FF" stroke-width="2" marker-end="url(#arrow)"/>
            <circle cx="580" cy="48" r="4" fill="#00D2FF"/>
            <text x="660" y="52" fill="#F8FAFC" font-family="JetBrains Mono" font-size="12" font-weight="700">y(t)</text>
            <path d="M 580 48 L 580 100 L 130 100 L 130 64" fill="none" stroke="#64748B" stroke-width="1.8" stroke-dasharray="4,4" marker-end="url(#arrow)"/>
            <text x="330" y="94" fill="#64748B" font-family="JetBrains Mono" font-size="10">Negative Unity Feedback [ -1 ]</text>
        </svg>
    """
    encoded = base64.b64encode(svg_code.strip().encode("utf-8")).decode("ascii")
    st.html(
        f'<div class="block-diagram-container">'
        f'<img class="control-loop-image" src="data:image/svg+xml;base64,{encoded}" '
        'alt="Unity negative feedback: reference, summing junction, PID controller, plant and output">'
        "</div>"
    )
