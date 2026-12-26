"""Shared palette + helpers for the profile assets.

"Cloud Cyber Enigma" palette, matched to src/imgs/harsha_gv_github_hero.svg as it
renders: navy canvas, white headline text, one neon green accent, slate labels.

Every SVG in this repo is built from these values so the README reads as one
system. Change a colour here, re-run the build scripts, and everything follows.
"""
from xml.sax.saxutils import escape

BG = "#050B12"        # canvas (gradient start)
BG_MID = "#07131A"    # canvas gradient middle
BG_END = "#090D1E"    # canvas gradient end
PANEL = "#081520"     # terminal window / card body
BORDER = "#1C2733"    # hairlines (≈ white at 9% on the canvas)
GRID = "#8BA3B5"      # grid tint (used at very low opacity)
ACCENT = "#39FF88"    # neon green — the only accent colour
TEXT = "#F8FAFC"      # white headline / primary text
SUBTLE = "#A4B4C4"    # secondary text (role tags)
MUTED = "#64748B"     # labels, captions
DIM = "#1E293B"       # empty bars / tracks
HAZE = "#00D9FF"      # only inside soft glows at ≤6% opacity, as in the original

# System fonts only: SVGs loaded through <img> on GitHub cannot fetch web fonts.
SANS = "Inter, ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO = ("ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, "
        "'Liberation Mono', 'DejaVu Sans Mono', monospace")

CHAR_W = 0.6  # monospace advance width as a fraction of font-size


def esc(s: str) -> str:
    return escape(str(s), {'"': "&quot;"})


def text_w(s: str, size: float) -> float:
    """Approximate rendered width of monospace text."""
    return len(s) * size * CHAR_W


def defs_common() -> str:
    """Grid, scanline pattern and phosphor glow shared by every card."""
    return f"""
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M32 0H0V32" fill="none" stroke="{GRID}" stroke-opacity=".065"/>
    </pattern>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#000" fill-opacity=".28"/>
    </pattern>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{BG}"/><stop offset=".55" stop-color="{BG_MID}"/><stop offset="1" stop-color="{BG_END}"/>
    </linearGradient>
    <radialGradient id="halo">
      <stop stop-color="{ACCENT}" stop-opacity=".16"/><stop offset=".55" stop-color="{HAZE}" stop-opacity=".06"/><stop offset="1" stop-color="{HAZE}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="beam" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{ACCENT}" stop-opacity="0"/>
      <stop offset=".5" stop-color="{ACCENT}" stop-opacity=".05"/>
      <stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/>
    </linearGradient>
    <filter id="glow" x="-20%" y="-50%" width="140%" height="200%">
      <feGaussianBlur stdDeviation="3" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="softglow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="6"/>
    </filter>"""


def css_common(h: int) -> str:
    """Keyframes reused across cards + the reduced-motion escape hatch."""
    return """
      @keyframes fadeUp { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }
      @keyframes fade   { from { opacity: 0; } to { opacity: 1; } }
      @keyframes blink  { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }
      @keyframes beam   { from { transform: translateY(-160px); } to { transform: translateY(__BEAM_END__px); } }
      @keyframes pulse  { 0%, 100% { opacity: .35; } 50% { opacity: 1; } }
      @keyframes spin   { to { transform: rotate(360deg); } }
      .fade   { opacity: 0; animation: fadeUp .7s cubic-bezier(.2,.7,.2,1) forwards; }
      .cursor { animation: blink 1.05s steps(1) infinite; }
      .beam   { animation: beam 7s linear infinite; }
      .pulse  { animation: pulse 2.4s ease-in-out infinite; }""".replace("__BEAM_END__", str(h + 20))


def reduced_motion(extra: str = "") -> str:
    return f"""
      @media (prefers-reduced-motion: reduce) {{
        *, *::before, *::after {{ animation: none !important; }}
        .fade {{ opacity: 1 !important; }}
        .beam {{ display: none; }}
        {extra}
      }}"""


def frame(w: int, h: int, rx: int = 18) -> str:
    """Outer card: background, grid and hairline border."""
    return f"""
  <rect width="{w}" height="{h}" rx="{rx}" fill="url(#bg)"/>
  <rect width="{w}" height="{h}" rx="{rx}" fill="url(#grid)"/>"""


def overlay(w: int, h: int, rx: int = 18, beam: bool = True) -> str:
    """CRT scanlines + travelling scan beam + border, drawn on top of content."""
    b = (f'<rect class="beam" y="0" width="{w}" height="140" fill="url(#beam)" '
         '/>') if beam else ""
    return f"""
  <g clip-path="url(#card)" pointer-events="none">
    {b}
    <rect width="{w}" height="{h}" fill="url(#scan)" opacity=".55"/>
  </g>
  <rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}" fill="none" stroke="{BORDER}" stroke-width="1.5"/>"""


def card_clip(w: int, h: int, rx: int = 18) -> str:
    return f'<clipPath id="card"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>'


# ───────────────────── light-mode twin ─────────────────────
# GitHub shows <picture><source media="(prefers-color-scheme: light)"> to readers on
# the light theme. Every builder writes NAME.svg and NAME-light.svg from one source by
# swapping the palette below, so the two variants can never drift apart.
LIGHT = {
    BG: "#FFFFFF", BG_MID: "#F7FAF9", BG_END: "#F1F6F4",
    PANEL: "#F6F8FA", BORDER: "#D0D7DE",
    ACCENT: "#0B8A47",            # deeper green: 4.6:1 on white, still reads as "the green"
    TEXT: "#0F172A", SUBTLE: "#475569", DIM: "#E2E8F0",
    "#07151A": "#ECFDF3", "#061017": "#FFFFFF",   # emblem core fills
    'fill="#000" fill-opacity=".28"': 'fill="#0F172A" fill-opacity=".035"',  # lighter scanlines
    'stdDeviation="3"': 'stdDeviation="1.2"',     # tighter glow on white
    # hero name lettering: denser fill, lighter highlight and halo so it holds up on white
    'stop-opacity="0.820"': 'stop-opacity="0.97"', 'stop-opacity="0.500"': 'stop-opacity="0.85"',
    'stop-opacity="0.501"': 'stop-opacity="0.22"', 'opacity="0.450"': 'opacity="0.18"',
}


def to_light(svg: str) -> str:
    for dark, light in LIGHT.items():
        svg = svg.replace(dark, light)
    return svg


def save_pair(path: str, svg: str) -> None:
    """Write path (dark) and path-light.svg (light twin)."""
    import os
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    root, ext = os.path.splitext(path)
    for p, body in ((path, svg), (f"{root}-light{ext}", to_light(svg))):
        with open(p, "w", encoding="utf-8") as f:
            f.write(body)
    print(f"wrote {os.path.relpath(os.path.normpath(path))} (+ -light)  {len(svg.encode()) / 1024:.1f} KB")
