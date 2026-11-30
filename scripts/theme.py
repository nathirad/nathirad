"""Shared look for every card: the "Noctenn night" palette, card frame and section header.

Standard library only, so the GitHub Action (activity.py) can use it without installing anything.
"""
import html
from types import SimpleNamespace

USER = "nathirad"
RAW = f"https://raw.githubusercontent.com/{USER}/{USER}"

FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, monospace"

# Night navy with a cyan -> violet aurora (cyan/navy carried over from the previous README).
INK, TEXT, MUTED, DIM = "#f8fafc", "#cbd5e1", "#94a3b8", "#64748b"
CYAN, VIOLET, EMERALD, AMBER, PINK, SKY = "#22d3ee", "#a78bfa", "#34d399", "#fbbf24", "#f472b6", "#60a5fa"
TILE = "#0f172a"

# Desktop cards are 1200 wide (shown at ~850px). Phone cards are 640 wide (shown at ~360px),
# so their type is larger relative to the canvas.
DESKTOP = SimpleNamespace(name="desktop", W=1200, X0=64, eb=16, h=48, body=22, lh=34, small=18.5, slh=28, top=68)
MOBILE = SimpleNamespace(name="mobile", W=640, X0=36, eb=18, h=42, body=25, lh=37, small=21, slh=30, top=64)


def esc(t):
    return html.escape(str(t), quote=True)


CSS = """
.pulse{animation:pulse 2.4s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.3}}
.bob{animation:bob 5s ease-in-out infinite}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}
.drift{animation:drift 16s ease-in-out infinite alternate}
.drift2{animation:drift 21s ease-in-out infinite alternate-reverse}
@keyframes drift{from{transform:translate(0,0)}to{transform:translate(46px,22px)}}
.tw{animation:tw 3.6s ease-in-out infinite}
@keyframes tw{0%,100%{opacity:1}50%{opacity:.4}}
@media (prefers-reduced-motion: reduce){.pulse,.bob,.drift,.drift2,.tw{animation:none}}
"""


def panel(W, H, body, title, aurora=((0.1, 0.05), (0.95, 1.0)), defs=""):
    """A rounded night-navy card with a dotted grid, two drifting aurora glows and a gradient edge."""
    (ax, ay), (bx, by) = aurora
    ry = max(H * 0.75, 280)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}">
<title>{esc(title)}</title>
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#040814"/><stop offset="1" stop-color="#0b1224"/></linearGradient>
<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="#94a3b8" fill-opacity=".09"/></pattern>
<radialGradient id="auA"><stop offset="0" stop-color="{CYAN}" stop-opacity=".22"/><stop offset=".55" stop-color="{CYAN}" stop-opacity=".06"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
<radialGradient id="auB"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".22"/><stop offset=".55" stop-color="{VIOLET}" stop-opacity=".06"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity=".6"/><stop offset=".45" stop-color="#ffffff" stop-opacity=".07"/><stop offset="1" stop-color="{VIOLET}" stop-opacity=".6"/></linearGradient>
<linearGradient id="ink" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
<clipPath id="card"><rect width="{W}" height="{H}" rx="24"/></clipPath>
{defs}
</defs>
<style>{CSS}</style>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#dots)"/>
<ellipse class="drift" cx="{W * ax:.0f}" cy="{H * ay:.0f}" rx="{W * 0.42:.0f}" ry="{ry:.0f}" fill="url(#auA)"/>
<ellipse class="drift2" cx="{W * bx:.0f}" cy="{H * by:.0f}" rx="{W * 0.42:.0f}" ry="{ry:.0f}" fill="url(#auB)"/>
{body}
</g>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="23" fill="none" stroke="url(#edge)" stroke-width="1.5"/>
</svg>'''


def header(m, num, key, title, path):
    """`01 // ABOUT_ME` eyebrow, a terminal-style path on the right and the section heading.
    Returns (svg, y of the heading baseline)."""
    y = m.top
    hy = y + m.h + 14
    return (f'<text x="{m.X0}" y="{y}" font-family="{MONO}" font-size="{m.eb}" font-weight="700" letter-spacing="2" fill="{CYAN}">'
            f'{num} <tspan fill="{DIM}">//</tspan> {esc(key)}</text>'
            f'<text x="{m.W - m.X0}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="{m.eb - 2}" fill="{DIM}">{esc(path)}</text>'
            f'<text x="{m.X0 - 2}" y="{hy}" font-family="{FONT}" font-size="{m.h}" font-weight="800" letter-spacing="-1.2" fill="{INK}">{esc(title)}</text>'), hy


def tile_stat(x, y, w, h, label, value, sub, color, frac, size=34):
    """GitSkins-style signal tile: label, big value, caption and a progress bar."""
    bw = w - 36
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{TILE}" fill-opacity=".72" stroke="#fff" stroke-opacity=".08"/>'
            f'<text x="{x + 18}" y="{y + 30}" font-family="{MONO}" font-size="{size * 0.38:.0f}" font-weight="700" letter-spacing="1.6" fill="{MUTED}">{esc(label)}</text>'
            f'<text x="{x + 18}" y="{y + 30 + size * 1.25:.0f}" font-family="{FONT}" font-size="{size}" font-weight="800" letter-spacing="-.5" fill="{color}">{esc(value)}</text>'
            f'<text x="{x + 18}" y="{y + h - 30}" font-family="{FONT}" font-size="{size * 0.42:.0f}" fill="{MUTED}">{esc(sub)}</text>'
            f'<rect x="{x + 18}" y="{y + h - 18}" width="{bw}" height="5" rx="2.5" fill="#fff" fill-opacity=".07"/>'
            f'<rect x="{x + 18}" y="{y + h - 18}" width="{max(bw * min(frac, 1), 6):.0f}" height="5" rx="2.5" fill="{color}"/>')
