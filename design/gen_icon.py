#!/usr/bin/env python3
"""Generate the NetSpeed app icon as SVG (1024x1024, macOS tile).

A speedometer gauge, raised toward the top of the tile, with a white Ethernet
glyph ( <...> ) centred below it. The gauge + glyph group is centred vertically.

Usage: python3 gen_icon.py [out.svg]      (default: icon.svg)
Render each app-icon size with rsvg-convert, e.g.
    rsvg-convert -w 1024 -h 1024 icon.svg -o icon_512x512@2x.png
"""
import math, sys

# ---------------------------------------------------------------- layout
CX = 512.0
R, BAND = 262.0, 50.0           # gauge band centerline radius, thickness
START, END = 150.0, 390.0       # arc sweep in screen degrees (opens at the bottom)
NEEDLE = 325.0                  # needle angle (upper-right => "fast")
GAUGE_UP, GAUGE_DOWN = 287.0, 156.0   # gauge extent above / below its centre

GLYPH_OFFSET = 200.0            # glyph top, measured down from the gauge hub
GLYPH_WIDTH = 330.0             # glyph width on the 1024 canvas

# Ethernet glyph, traced from Apple's Ethernet symbol, native 960 x 481 space
ETH_W, ETH_H = 960.0, 481.0

glyph_h = GLYPH_WIDTH * ETH_H / ETH_W
CY = 512 - (max(GAUGE_DOWN, GLYPH_OFFSET + glyph_h) - GAUGE_UP) / 2   # centre the group
GLYPH_TOP = CY + GLYPH_OFFSET

def P(r, deg):
    a = math.radians(deg)
    return (CX + r * math.cos(a), CY + r * math.sin(a))

def fmt(p):
    return f"{p[0]:.2f},{p[1]:.2f}"

# --- gauge arcs ---
bg_s, bg_e = P(R, START), P(R, END)
fill_e = P(R, NEEDLE)
bg_arc   = f"M {fmt(bg_s)} A {R} {R} 0 1 1 {fmt(bg_e)}"       # 240deg, over the top
fill_arc = f"M {fmt(bg_s)} A {R} {R} 0 0 1 {fmt(fill_e)}"     # 150->needle

# --- ticks ---
ticks = []
d = START
while d <= END + 0.1:
    po, pi = P(232, d), P(208, d)
    ticks.append(f'<line x1="{po[0]:.2f}" y1="{po[1]:.2f}" x2="{pi[0]:.2f}" y2="{pi[1]:.2f}"/>')
    d += 40.0

# --- needle (kite: tip, two base corners, counterweight tail) ---
nd = math.radians(NEEDLE)
dx, dy = math.cos(nd), math.sin(nd)
px, py = -math.sin(nd), math.cos(nd)
T    = (CX + 250 * dx, CY + 250 * dy)
B1   = (CX + 22 * px,  CY + 22 * py)
B2   = (CX - 22 * px,  CY - 22 * py)
TAIL = (CX - 60 * dx,  CY - 60 * dy)
needle_pts = " ".join(fmt(p) for p in (T, B1, TAIL, B2))

# --- Ethernet glyph: two 45-degree chevrons and three dots ---
t = 100.5                       # horizontal thickness of each chevron arm
c = t / 2                       # arm end-cap offset
left = [(0, 240.5), (240, 0.5), (240 + c, 0.5 + c), (t, 240.5), (240 + c, 480.5 - c), (240, 480.5)]
right = [(959 - x, y) for x, y in left]
chevrons = "".join('<polygon points="' + " ".join(fmt(p) for p in pts) + '"/>' for pts in (left, right))
dots = "".join(f'<circle cx="{x}" cy="240.5" r="64"/>' for x in (300.5, 479, 657.5))
gs = GLYPH_WIDTH / ETH_W
glyph_tf = f"translate({CX - GLYPH_WIDTH / 2:.2f},{GLYPH_TOP:.2f}) scale({gs:.4f})"

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">
  <defs>
    <linearGradient id="tile" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#3A9DFF"/>
      <stop offset="1" stop-color="#005FE0"/>
    </linearGradient>
    <linearGradient id="gloss" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0"    stop-color="#ffffff" stop-opacity="0.22"/>
      <stop offset="0.45" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="needle" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FF4B3E"/>
      <stop offset="1" stop-color="#DC0A00"/>
    </linearGradient>
    <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="16" stdDeviation="20" flood-color="#001634" flood-opacity="0.34"/>
    </filter>
    <clipPath id="tileclip"><rect x="100" y="100" width="824" height="824" rx="185" ry="185"/></clipPath>
  </defs>

  <!-- tile + gloss -->
  <rect x="100" y="100" width="824" height="824" rx="185" ry="185" fill="url(#tile)" filter="url(#shadow)"/>
  <rect x="100" y="100" width="824" height="824" rx="185" ry="185" fill="url(#gloss)" clip-path="url(#tileclip)"/>

  <!-- gauge -->
  <path d="{bg_arc}" fill="none" stroke="#ffffff" stroke-opacity="0.20" stroke-width="{BAND}" stroke-linecap="round"/>
  <path d="{fill_arc}" fill="none" stroke="#ffffff" stroke-opacity="0.96" stroke-width="{BAND}" stroke-linecap="round"/>
  <g stroke="#ffffff" stroke-opacity="0.55" stroke-width="7" stroke-linecap="round">
    {"".join(ticks)}
  </g>

  <!-- needle + hub -->
  <polygon points="{needle_pts}" fill="url(#needle)"/>
  <circle cx="{CX}" cy="{CY:.2f}" r="32" fill="#ffffff"/>
  <circle cx="{CX}" cy="{CY:.2f}" r="13" fill="#0B4FBF"/>

  <!-- Ethernet glyph -->
  <g fill="#ffffff" fill-opacity="0.96" transform="{glyph_tf}">{chevrons}{dots}</g>
</svg>
'''

out = sys.argv[1] if len(sys.argv) > 1 else "icon.svg"
with open(out, "w") as f:
    f.write(svg)
print(f"wrote {out}")
