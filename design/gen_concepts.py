#!/usr/bin/env python3
"""Generate NetSpeed icon concepts: full-size speedometer moved up, white Ethernet glyph below.

Usage: python3 gen_concepts.py [outdir]   (default: ./concepts)
Writes one SVG per concept; render with rsvg-convert.
"""
import math, os, sys

# ---------------------------------------------------------------- gauge (same geometry as gen_icon.py)
CX, CY0 = 512.0, 578.0
R, BAND = 262.0, 50.0
START, END, NEEDLE = 150.0, 390.0, 325.0

def fmt(p):
    return f"{p[0]:.2f},{p[1]:.2f}"

def gauge_markup(cy):
    def P(r, deg):
        a = math.radians(deg)
        return (CX + r * math.cos(a), cy + r * math.sin(a))
    bg_s, bg_e, fill_e = P(R, START), P(R, END), P(R, NEEDLE)
    ticks, d = [], START
    while d <= END + 0.1:
        po, pi = P(232, d), P(208, d)
        ticks.append(f'<line x1="{po[0]:.2f}" y1="{po[1]:.2f}" x2="{pi[0]:.2f}" y2="{pi[1]:.2f}"/>')
        d += 40.0
    nd = math.radians(NEEDLE)
    dx, dy, px, py = math.cos(nd), math.sin(nd), -math.sin(nd), math.cos(nd)
    pts = [(CX + 250 * dx, cy + 250 * dy), (CX + 22 * px, cy + 22 * py),
           (CX - 60 * dx, cy - 60 * dy), (CX - 22 * px, cy - 22 * py)]
    return f'''
  <path d="M {fmt(bg_s)} A {R} {R} 0 1 1 {fmt(bg_e)}" fill="none" stroke="#ffffff" stroke-opacity="0.20" stroke-width="{BAND}" stroke-linecap="round"/>
  <path d="M {fmt(bg_s)} A {R} {R} 0 0 1 {fmt(fill_e)}" fill="none" stroke="#ffffff" stroke-opacity="0.96" stroke-width="{BAND}" stroke-linecap="round"/>
  <g stroke="#ffffff" stroke-opacity="0.55" stroke-width="7" stroke-linecap="round">{"".join(ticks)}</g>
  <polygon points="{" ".join(fmt(p) for p in pts)}" fill="url(#needle)"/>
  <circle cx="{CX}" cy="{cy}" r="32" fill="#ffffff"/>
  <circle cx="{CX}" cy="{cy}" r="13" fill="#0B4FBF"/>'''

# gauge vertical extent relative to its centre: top of band -287, bottom of arc-end caps +156
GAUGE_UP, GAUGE_DOWN = 287.0, 156.0

# ---------------------------------------------------------------- Ethernet glyph
# Traced from design/Apple_Ethernet_Symbol.png, native 960 x 481 space.
# `bold` thickens the chevrons and dots (1.0 = as drawn) for small-size legibility.
ETH_W, ETH_H = 960.0, 481.0
def ethernet(paint, bold=1.0):
    t = 100.5 * bold                    # horizontal thickness of each chevron arm
    c = t / 2                           # arm end-cap offset (45-degree arms)
    r = 64.0 * bold ** 0.5            # dots grow less so they don't crowd
    left = [(0, 240.5), (240, 0.5), (240 + c, 0.5 + c), (t, 240.5), (240 + c, 480.5 - c), (240, 480.5)]
    right = [(959 - x, y) for x, y in left]
    dots = "".join(f'<circle cx="{x}" cy="240.5" r="{r:.1f}"/>' for x in (300.5, 479, 657.5))
    poly = lambda pts: '<polygon points="' + " ".join(fmt(p) for p in pts) + '"/>'
    return f'<g fill="{paint}">{poly(left)}{poly(right)}{dots}</g>'

def place(markup, cx, top, width):
    s = width / ETH_W
    return f'<g transform="translate({cx - width / 2:.2f},{top:.2f}) scale({s:.4f})">{markup}</g>'

# ---------------------------------------------------------------- tile
TILE = '<rect x="100" y="100" width="824" height="824" rx="185" ry="185"'
DEFS = '''
  <defs>
    <linearGradient id="tile" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#3A9DFF"/><stop offset="1" stop-color="#005FE0"/>
    </linearGradient>
    <linearGradient id="gloss" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.22"/><stop offset="0.45" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="needle" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FF4B3E"/><stop offset="1" stop-color="#DC0A00"/>
    </linearGradient>
    <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="16" stdDeviation="20" flood-color="#001634" flood-opacity="0.34"/>
    </filter>
    <clipPath id="tileclip">''' + TILE + '''/></clipPath>
  </defs>'''

def icon(gauge_cy, glyph_top, glyph_width, bold=1.0):
    glyph = place(ethernet("#ffffff", bold), CX, glyph_top, glyph_width)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">{DEFS}
  {TILE} fill="url(#tile)" filter="url(#shadow)"/>
  {TILE} fill="url(#gloss)" clip-path="url(#tileclip)"/>
  {gauge_markup(gauge_cy)}
  <g fill-opacity="0.96">{glyph}</g>
</svg>
'''

# Each concept: glyph top offset below the gauge hub, glyph width, glyph weight.
# The gauge (full size) + glyph group is centred vertically on the tile.
CONCEPTS = {
    # 1 — glyph tucked into the gauge's open bottom, between the arc ends
    "1_nestled":        (102, 250, 1.15),
    # 2 — gauge raised, glyph sits just below the arc ends
    "2_stacked":        (196, 270, 1.10),
    # 3 — larger glyph below the gauge
    "3_stacked_large":  (200, 330, 1.00),
    # 4 — like 2 but a heavier glyph, for small-size legibility
    "4_stacked_bold":   (196, 270, 1.30),
}

def layout(offset, width):
    """Return (gauge_cy, glyph_top) centring the gauge+glyph group on the tile (y=512)."""
    glyph_h = width * ETH_H / ETH_W
    bottom_from_cy = max(GAUGE_DOWN, offset + glyph_h)
    cy = 512 - (bottom_from_cy - GAUGE_UP) / 2
    return cy, cy + offset

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "concepts"
    os.makedirs(out, exist_ok=True)
    for name, args in CONCEPTS.items():
        offset, w, bold = args
        cy, top = layout(offset, w)
        print(f"{name}: gauge {cy - GAUGE_UP:.0f}-{cy + GAUGE_DOWN:.0f}, glyph {top:.0f}-{top + w * ETH_H / ETH_W:.0f}")
        with open(os.path.join(out, f"{name}.svg"), "w") as f:
            f.write(icon(cy, top, w, bold))
