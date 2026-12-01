#!/usr/bin/env python3
"""Build the static, animated SVG panels used by README.md.

    python src/scripts/build_static.py
        -> src/banner/hero.svg, src/banner/footer.svg   (full-width banners)
        -> src/imgs/focus.svg,  src/imgs/stack.svg      (section panels)

Edit the DATA section below (roles, focus areas, stack) and re-run. Pure stdlib.
All animation is CSS inside the SVG, which GitHub plays when the file is shown
through an <img> tag. JavaScript and web fonts are stripped there, so neither is used.
"""
import math
import os

from theme import (ACCENT, BG, BORDER, CYAN, DIM, MONO, MUTED, PANEL, SUBTLE, TEXT, VIOLET,
                   card_clip, css_common, defs_common, esc, frame, overlay,
                   reduced_motion, text_w)

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BANNER = os.path.join(SRC, "banner")
IMGS = os.path.join(SRC, "imgs")

# ───────────────────────────── DATA ─────────────────────────────
NAME = "harsha g v"
ROLES = [
    "Cloud Security Engineer",
    "DevSecOps SME",
    "Zero Trust Advocate",
    "Application Security Engineer",
]
TAGLINE = ("I build secure cloud systems ", "that withstand threats.")
HERO_CAPTION = "AWS · AZURE · KUBERNETES  //  SYDNEY"
RADAR_LABELS = ["IDENTITY", "CLOUD", "APPSEC", "AI · IR"]

FOCUS = [  # (title, subtitle, icon)
    ("eBPF", "runtime defense", "ebpf"),
    ("Agentic AI", "autonomous response", "agent"),
    ("PQC + FHE", "post-quantum privacy", "lock"),
    ("Blockchain", "immutable audit trails", "chain"),
]

# Not on CV — re-add only if you can speak to real use: Sysdig, Ansible, Podman
STACK = [  # grouped by function, not alphabet
    ("Cloud & Platform", ["AWS", "Azure", "Kubernetes", "Docker", "Terraform", "Cloudflare"]),
    ("Identity & Secrets", ["Teleport", "Entra ID", "Duo", "HashiCorp Vault", "Jamf", "Intune"]),
    ("DevSecOps & AppSec", ["Snyk", "Trivy", "Checkov", "GitHub Advanced Security", "SonarQube",
                            "Azure DevOps", "GitHub Actions", "Burp Suite", "OWASP ZAP"]),
    ("Cloud & Container Sec", ["Falco", "StackRox", "AWS Security Hub", "GuardDuty",
                               "Defender for Cloud", "Aqua Security"]),
    ("Detection & Response", ["CrowdStrike", "SentinelOne", "Splunk", "ELK Stack",
                              "Microsoft Sentinel", "Wazuh", "Zscaler", "Tenable Nessus"]),
    ("Observability", ["Datadog", "Prometheus", "Grafana"]),
    ("Languages", ["Python", "Go", "Bash"]),
]

FOOTER_TEXT = "thanks for stopping by"
VERSION = "v3.1"


# ───────────────────────────── helpers ─────────────────────────────
def svg_open(w, h, title, desc):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d" font-family="{MONO}">\n'
            f'  <title id="t">{esc(title)}</title>\n  <desc id="d">{esc(desc)}</desc>')


def write(folder, name, body):
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(body)
    print(f"wrote {os.path.relpath(os.path.normpath(path))}  ({len(body.encode()) / 1024:.1f} KB)")


class Typer:
    """Typewriter reveal: a panel-coloured cover with a cursor slides off the text.

    Uses transforms only (no animated clip geometry) so it behaves the same in
    Chrome, Firefox and Safari. The cover is clipped to the terminal window.
    """

    def __init__(self):
        self.css = []
        self.n = 0

    def line(self, x, y, size, start, dur, parts, keep_cursor=False, cover_w=760):
        """parts: list of (text, fill, extra_attrs)."""
        self.n += 1
        k = f"ty{self.n}"
        full = "".join(p[0] for p in parts)
        dist = text_w(full, size) + 2
        spans = "".join(f'<tspan fill="{c}"{a}>{esc(t)}</tspan>' for t, c, a in parts)
        cur_h = size * 1.15
        self.css.append(
            f"@keyframes {k} {{ from {{ transform: translateX(0); }} to {{ transform: translateX({dist:.1f}px); }} }}\n"
            f"      .{k} {{ animation: {k} {dur}s steps({max(len(full), 1)}) {start}s both; }}")
        cursor_cls = "cursor" if keep_cursor else f"{k}c"
        if not keep_cursor:
            self.css.append(
                f".{k}c {{ animation: fadeOut .01s linear {start + dur + .35:.2f}s both; }}")
        else:
            self.css.append(
                f".{k}k {{ animation: blink 1.05s steps(1) {start + dur:.2f}s infinite; }}")
            cursor_cls = f"{k}k"
        return f"""
    <text x="{x}" y="{y}" font-size="{size}" xml:space="preserve">{spans}</text>
    <g class="{k} cover">
      <rect x="{x}" y="{y - size}" width="{cover_w}" height="{size * 1.45:.1f}" fill="{PANEL}"/>
      <rect class="{cursor_cls}" x="{x + 1}" y="{y - size * .86:.1f}" width="{size * .55:.1f}" height="{cur_h:.1f}" fill="{ACCENT}"/>
    </g>"""


# ───────────────────────────── HERO ─────────────────────────────
def hero():
    W, H = 1200, 420
    wx, wy, ww, wh = 36, 36, 720, 348          # terminal window
    tx = wx + 32                                # text x
    t = Typer()
    css = [css_common(H), "@keyframes fadeOut { to { opacity: 0; } }"]

    body = []
    # window chrome
    body.append(f"""
  <g>
    <rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="14" fill="{PANEL}" stroke="{BORDER}" stroke-width="1.5"/>
    <path d="M{wx} {wy + 38}H{wx + ww}" stroke="{BORDER}" stroke-width="1.5"/>
    <circle cx="{wx + 22}" cy="{wy + 19}" r="6" fill="#FF5F57" fill-opacity=".85"/>
    <circle cx="{wx + 42}" cy="{wy + 19}" r="6" fill="#FEBC2E" fill-opacity=".85"/>
    <circle cx="{wx + 62}" cy="{wy + 19}" r="6" fill="#28C840" fill-opacity=".85"/>
    <text x="{wx + ww / 2}" y="{wy + 24}" font-size="13" fill="{MUTED}" text-anchor="middle" letter-spacing="1">harsha@sec-ops: ~ — zsh</text>
    <text x="{wx + ww - 20}" y="{wy + 24}" font-size="12" fill="{ACCENT}" text-anchor="end"><tspan class="pulse">●</tspan> secure</text>
  </g>""")

    lines = []
    # 1 — whoami
    lines.append(t.line(tx, 112, 21, .4, .55, [("$ ", ACCENT, ""), ("whoami", TEXT, "")]))
    # 2 — name, big + glow + occasional glitch
    css.append(f"""
      @keyframes glitchA {{ 0%, 92%, 100% {{ opacity: 0; transform: none; }} 93% {{ opacity: .8; transform: translate(-3px, 1px); }} 95% {{ opacity: .6; transform: translate(2px, -1px); }} 97% {{ opacity: 0; }} }}
      @keyframes glitchB {{ 0%, 92%, 100% {{ opacity: 0; transform: none; }} 94% {{ opacity: .7; transform: translate(3px, -1px); }} 96% {{ opacity: .5; transform: translate(-2px, 1px); }} 98% {{ opacity: 0; }} }}
      .gA {{ animation: glitchA 7s steps(1) 4s infinite; opacity: 0; }}
      .gB {{ animation: glitchB 7s steps(1) 4s infinite; opacity: 0; }}""")
    lines.append(f"""
    <g class="fade" style="animation-delay:1.15s">
      <text x="{tx - 2}" y="174" font-size="58" font-weight="700" fill="url(#accent)" filter="url(#glow)" letter-spacing="-1">{esc(NAME)}</text>
      <text class="gA" x="{tx - 2}" y="174" font-size="58" font-weight="700" fill="{CYAN}" letter-spacing="-1">{esc(NAME)}</text>
      <text class="gB" x="{tx - 2}" y="174" font-size="58" font-weight="700" fill="{VIOLET}" fill-opacity=".8" letter-spacing="-1">{esc(NAME)}</text>
    </g>""")
    # 3 — cat role
    lines.append(t.line(tx, 220, 21, 1.8, .6, [("$ ", ACCENT, ""), ("cat ./role", TEXT, "")]))
    # 4 — rotating roles
    slot, cycle = 3.0, 3.0 * len(ROLES)
    first = 2.7
    in_pct, out_pct = 100 * .02, 100 * (slot / cycle - .02)
    css.append(f"""
      @keyframes roleShow {{ 0% {{ opacity: 0; }} {in_pct:.1f}% {{ opacity: 1; }} {out_pct:.1f}% {{ opacity: 1; }} {100 * slot / cycle:.1f}% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}
      .role {{ opacity: 0; animation: roleShow {cycle}s linear infinite both; }}""")
    role_svg = []
    for i, r in enumerate(ROLES):
        d = first + i * slot
        dist = text_w("> " + r, 26) + 4
        type_pct = 100 * (.75 / cycle)
        css.append(f"""
      @keyframes rt{i} {{ 0% {{ transform: translateX(0); }} {type_pct:.1f}% {{ transform: translateX({dist:.1f}px); }} 100% {{ transform: translateX({dist:.1f}px); }} }}
      .r{i} {{ animation-delay: {d}s; }}
      .rt{i} {{ animation: rt{i} {cycle}s steps({len(r) + 2}, end) {d}s infinite both; }}""")
        role_svg.append(f"""
    <g class="role r{i}">
      <text x="{tx}" y="262" font-size="26" font-weight="600" xml:space="preserve"><tspan fill="{MUTED}">&gt; </tspan><tspan fill="{CYAN}">{esc(r)}</tspan></text>
      <g class="rt{i} cover">
        <rect x="{tx}" y="234" width="760" height="38" fill="{PANEL}"/>
        <rect class="cursor" x="{tx + 1}" y="239" width="14" height="29" fill="{CYAN}"/>
      </g>
    </g>""")
    lines.append("".join(role_svg))
    # 5 — tagline (comment style)
    lines.append(f"""
    <text class="fade" style="animation-delay:3.4s" x="{tx}" y="306" font-size="19" xml:space="preserve"><tspan fill="{MUTED}"># </tspan><tspan fill="{TEXT}">{esc(TAGLINE[0])}</tspan><tspan fill="url(#accent)">{esc(TAGLINE[1])}</tspan></text>""")
    # 6 — posture scan with progress bar
    cmd = "./posture --scan "
    lines.append(t.line(tx, 352, 19, 4.0, .7, [("$ ", ACCENT, ""), (cmd, TEXT, "")], cover_w=230))
    bx = tx + text_w("$ " + cmd, 19) + 6
    css.append("""
      @keyframes fill { from { transform: scaleX(0); } to { transform: scaleX(1); } }
      .bar { transform-box: fill-box; transform-origin: 0 50%; animation: fill 1.6s cubic-bezier(.6,.1,.3,1) 4.9s both; }""")
    lines.append(f"""
    <g class="fade" style="animation-delay:4.8s">
      <rect x="{bx}" y="338" width="170" height="16" rx="3" fill="none" stroke="{DIM}" stroke-width="1.5"/>
      <rect class="bar" x="{bx + 3}" y="341" width="164" height="10" rx="2" fill="url(#accent)"/>
    </g>
    <text class="fade" style="animation-delay:6.6s" x="{bx + 186}" y="352" font-size="19" fill="{ACCENT}">hardened ✓</text>
    <rect style="opacity:0;animation:blink 1.05s steps(1) 6.6s infinite" x="{bx + 186 + text_w('hardened ✓ ', 19)}" y="336" width="10" height="20" fill="{ACCENT}"/>""")
    body.append(f'\n  <g clip-path="url(#win)">{"".join(lines)}\n  </g>')

    # ── radar ──
    cx, cy, R, period = 978, 205, 140, 4.0
    css.append(f"""
      .sweep {{ animation: spin {period}s linear infinite; transform-origin: 0 0; }}
      @keyframes blip {{ 0% {{ opacity: 1; transform: scale(1.8); }} 55% {{ opacity: .18; transform: scale(1); }} 100% {{ opacity: .18; transform: scale(1); }} }}
      .blip {{ transform-box: fill-box; transform-origin: center; animation: blip {period}s ease-out infinite; opacity: .18; }}
      @keyframes ring {{ from {{ r: 0; opacity: .5; }} to {{ r: {R}px; opacity: 0; }} }}
      .ring {{ animation: ring {period}s ease-out infinite; }}""")
    rings = "".join(f'<circle r="{R * f:.0f}" fill="none" stroke="{ACCENT}" stroke-opacity="{o}"/>'
                    for f, o in [(.75, .2), (.5, .2), (.25, .2)]) + \
        f'<circle r="{R}" fill="none" stroke="url(#accent)" stroke-width="2" stroke-opacity=".75"/>' + \
        f'<circle r="{R + 18}" fill="none" stroke="{CYAN}" stroke-opacity=".1"/>'

    ticks = "".join(
        f'<path d="M{R * math.cos(math.radians(a)):.1f} {R * math.sin(math.radians(a)):.1f} '
        f'L{(R - (8 if a % 30 == 0 else 4)) * math.cos(math.radians(a)):.1f} '
        f'{(R - (8 if a % 30 == 0 else 4)) * math.sin(math.radians(a)):.1f}" stroke="{ACCENT}" stroke-opacity=".45"/>'
        for a in range(0, 360, 10))
    slices = []
    n_sl, span = 16, 4
    for i in range(n_sl):
        a1 = -i * span
        a0 = a1 - span - .4
        p0 = (R * math.cos(math.radians(a0)), R * math.sin(math.radians(a0)))
        p1 = (R * math.cos(math.radians(a1)), R * math.sin(math.radians(a1)))
        op = .34 * (1 - i / n_sl) ** 1.6
        slices.append(f'<path d="M0 0L{p0[0]:.1f} {p0[1]:.1f}A{R} {R} 0 0 1 {p1[0]:.1f} {p1[1]:.1f}Z" fill="{ACCENT}" fill-opacity="{op:.3f}"/>')
    blips = []
    for bi, (ang, rf) in enumerate([(32, .62), (118, .82), (163, .4), (214, .7), (262, .5), (318, .86), (348, .3)]):
        bx_, by_ = R * rf * math.cos(math.radians(ang)), R * rf * math.sin(math.radians(ang))
        delay = ang / 360 * period - period
        blips.append(f'<circle class="blip" style="animation-delay:{delay:.2f}s" cx="{bx_:.1f}" cy="{by_:.1f}" r="4" fill="{(ACCENT, CYAN, VIOLET)[bi % 3]}" filter="url(#glow)"/>')
    lbl = RADAR_LABELS
    dg = round((R + 12) * .7071)
    body.append(f"""
  <g transform="translate({cx} {cy})">
    <circle r="{R + 40}" fill="url(#halo)"/>
    {rings}{ticks}
    <path d="M{-R} 0H{R}M0 {-R}V{R}" stroke="{ACCENT}" stroke-opacity=".14" stroke-dasharray="2 6"/>
    <circle class="ring" r="0" fill="none" stroke="{VIOLET}" stroke-opacity=".8"/>
    <g class="sweep">{"".join(slices)}<path d="M0 0H{R}" stroke="{ACCENT}" stroke-width="2" stroke-opacity=".9"/></g>
    {"".join(blips)}
    <g class="pulse">
      <path d="M0 -24 L19 -16 V-1 C19 13 9 23 0 27 C-9 23 -19 13 -19 -1 V-16 Z" fill="{BG}" stroke="{ACCENT}" stroke-width="2"/>
      <path d="M-8 1 L-2 7 L9 -6" fill="none" stroke="{ACCENT}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
    </g>
  </g>
  <g font-size="13" letter-spacing="2" fill="{MUTED}">
    <text x="{cx - dg}" y="{cy - dg}" text-anchor="end">{esc(lbl[0])}</text>
    <text x="{cx + dg}" y="{cy - dg}">{esc(lbl[1])}</text>
    <text x="{cx - dg}" y="{cy + dg + 10}" text-anchor="end">{esc(lbl[2])}</text>
    <text x="{cx + dg}" y="{cy + dg + 10}">{esc(lbl[3])}</text>
  </g>
  <text x="{cx}" y="{H - 22}" font-size="13" letter-spacing="2" fill="{MUTED}" text-anchor="middle"><tspan fill="{ACCENT}" class="pulse">● </tspan>{esc(HERO_CAPTION)}</text>""")

    extra = (".cover { display: none; } .role { opacity: 0 !important; } .r0 { opacity: 1 !important; } "
             ".gA, .gB { display: none; } .blip { opacity: .7; } .ring { display: none; }")
    return f"""{svg_open(W, H, f"> hello, {NAME} here", "Animated terminal banner: whoami returns harsha g v; roles rotate through " + ", ".join(ROLES) + "; a radar scope sweeps identity, cloud, appsec and AI / IR quadrants.")}
  <defs>
    {defs_common()}
    {card_clip(W, H, 20)}
    <radialGradient id="halo"><stop stop-color="{ACCENT}" stop-opacity=".16"/><stop offset=".55" stop-color="{CYAN}" stop-opacity=".06"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
    <clipPath id="win"><rect x="{wx}" y="{wy + 39}" width="{ww}" height="{wh - 40}" rx="12"/></clipPath>
    <style>{"".join(css)}
      {" ".join(t.css)}{reduced_motion(extra)}
    </style>
  </defs>
  {frame(W, H, 20)}{"".join(body)}
  {overlay(W, H, 20)}
</svg>
"""


# ───────────────────────────── FOCUS ─────────────────────────────
ICONS = {
    "ebpf": """<path d="M0 -18 L15.6 -9 V9 L0 18 L-15.6 9 V-9 Z" fill="none"/>
      <circle r="4.5" fill="{a}"/><path d="M0 -4.5V-18M3.9 2.3L15.6 9M-3.9 2.3L-15.6 9"/>""",
    "agent": """<circle cx="0" cy="-14" r="4.5"/><circle cx="-14" cy="10" r="4.5"/><circle cx="14" cy="10" r="4.5"/>
      <circle r="5" fill="{a}"/><path d="M0 -9.5V-5M-10.2 7.4L-4.3 2.6M10.2 7.4L4.3 2.6M-9.5 10H9.5" stroke-dasharray="2 3"/>""",
    "lock": """<rect x="-14" y="-3" width="28" height="22" rx="4"/><path d="M-9 -3V-9a9 9 0 0 1 18 0V-3"/>
      <g fill="{a}" stroke="none"><circle cx="-6" cy="4" r="1.6"/><circle cx="0" cy="4" r="1.6"/><circle cx="6" cy="4" r="1.6"/>
      <circle cx="-6" cy="11" r="1.6"/><circle cx="0" cy="11" r="1.6"/><circle cx="6" cy="11" r="1.6"/></g>""",
    "chain": """<rect x="-21" y="-7" width="12" height="14" rx="3"/><rect x="-6" y="-7" width="12" height="14" rx="3" fill="{a}" fill-opacity=".25"/>
      <rect x="9" y="-7" width="12" height="14" rx="3"/><path d="M-9 0H-6M6 0H9"/>""",
}


def focus():
    W, H = 1000, 196
    m, g = 0, 16
    cw = (W - 2 * m - 3 * g) / 4
    ch = H - 24
    css = [css_common(H), """
      @keyframes orbit { to { transform: rotate(360deg); } }
      .orb { animation: orbit 14s linear infinite; transform-origin: 0 0; }"""]
    cards = []
    for i, (title, sub, icon) in enumerate(FOCUS):
        x = m + i * (cw + g)
        y = 12
        d = .15 + i * .18
        track_w = cw - 48
        css.append(f"@keyframes seek{i} {{ from {{ transform: translateX(-60px); }} to {{ transform: translateX({track_w + 60:.0f}px); }} }}\n"
                   f"      .s{i} {{ animation: seek{i} 2.8s cubic-bezier(.45,0,.55,1) {i * .7:.1f}s infinite; }}")
        cards.append(f"""
  <g class="fade" style="animation-delay:{d:.2f}s">
    <rect x="{x}" y="{y}" width="{cw:.1f}" height="{ch}" rx="14" fill="url(#bg)" stroke="{BORDER}" stroke-width="1.5"/>
    <text x="{x + 24}" y="{y + 32}" font-size="13" fill="{MUTED}" letter-spacing="2">0{i + 1}</text>
    <text x="{x + cw - 24:.1f}" y="{y + 32}" font-size="12" fill="{ACCENT}" text-anchor="end" letter-spacing="1"><tspan class="pulse" style="animation-delay:{i * .5}s">●</tspan> exploring</text>
    <g transform="translate({x + 46} {y + 76})" fill="none" stroke="{ACCENT}" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round">
      <circle r="27" stroke="{BORDER}" stroke-width="1.5"/>
      <g class="orb" style="animation-delay:-{i * 3}s"><circle cx="27" cy="0" r="2.4" fill="{VIOLET}" stroke="none"/></g>
      {ICONS[icon].format(a=ACCENT)}
    </g>
    <text x="{x + 88}" y="{y + 84}" font-size="21" font-weight="700" fill="{TEXT}">{esc(title)}</text>
    <text x="{x + 24}" y="{y + 130}" font-size="14" fill="{SUBTLE}">{esc(sub)}</text>
    <svg x="{x + 24}" y="{y + ch - 24}" width="{track_w:.0f}" height="4" overflow="hidden">
      <rect width="100%" height="4" rx="2" fill="{DIM}"/>
      <rect class="seek s{i}" width="60" height="4" rx="2" fill="url(#accent)"/>
    </svg>
  </g>""")
    return f"""{svg_open(W, H, "Currently exploring", "Four focus areas: " + "; ".join(f"{t} — {s}" for t, s, _ in FOCUS) + ".")}
  <defs>
    {defs_common()}
    <style>{"".join(css)}{reduced_motion(".seek { transform: translateX(0); }")}
    </style>
  </defs>{"".join(cards)}
</svg>
"""


# ───────────────────────────── STACK ─────────────────────────────
def stack():
    W = 1000
    pad, label_w = 28, 268
    fs, chip_h, gx, gy = 15, 32, 9, 10
    chip_x0, chip_max = pad + label_w, W - pad
    rows, y = [], 74
    css = []
    k = 0
    for ri, (label, items) in enumerate(STACK):
        x, row_y = chip_x0, y
        chips = []
        for j, it in enumerate(items):
            cw = text_w(it, fs) + 34
            if x + cw > chip_max:
                x, row_y = chip_x0, row_y + chip_h + gy
            d = .25 + ri * .16 + j * .035
            chips.append(f"""
      <g class="fade" style="animation-delay:{d:.2f}s"><rect x="{x:.1f}" y="{row_y}" width="{cw:.1f}" height="{chip_h}" rx="8" fill="{PANEL}" stroke="{BORDER}" stroke-width="1.2"/><circle cx="{x + 14:.1f}" cy="{row_y + chip_h / 2}" r="3" fill="{ACCENT}"/><text x="{x + 24:.1f}" y="{row_y + chip_h / 2 + fs * .35:.1f}" font-size="{fs}" fill="{TEXT}">{esc(it)}</text></g>""")
            x += cw + gx
            k += 1
        block_h = row_y + chip_h - y
        rows.append(f"""
    <g>
      <text class="fade" style="animation-delay:{.2 + ri * .16:.2f}s" x="{pad}" y="{y + 21}" font-size="13" font-weight="700" fill="{CYAN}" letter-spacing="1.5"><tspan fill="{MUTED}">{ri + 1:02d}  </tspan>{esc(label.upper())}</text>{"".join(chips)}
    </g>""")
        y += block_h + 22
        if ri < len(STACK) - 1:
            rows.append(f'\n    <path d="M{pad} {y - 11}H{W - pad}" stroke="{BORDER}" stroke-dasharray="3 5"/>')
    H = y + 10
    total = sum(len(i) for _, i in STACK)
    return f"""{svg_open(W, H, "Tech stack", "; ".join(f"{l}: {', '.join(i)}" for l, i in STACK))}
  <defs>
    {defs_common()}
    {card_clip(W, H)}
    <style>{css_common(H)}{"".join(css)}{reduced_motion()}
    </style>
  </defs>
  {frame(W, H)}
  <text x="{pad}" y="44" font-size="15" xml:space="preserve"><tspan fill="{ACCENT}">$ </tspan><tspan fill="{TEXT}">ls ~/stack --group-by=function</tspan><tspan fill="{MUTED}">   # {total} tools · {len(STACK)} domains</tspan></text>{"".join(rows)}
  {overlay(W, H)}
</svg>
"""


# ───────────────────────────── FOOTER ─────────────────────────────
def footer():
    W, H = 1000, 118
    base = 84
    # heartbeat polyline across the width
    pts, x = [], 0
    beat = [(0, 0), (10, -4), (16, 0), (22, 0), (27, 10), (33, -30), (40, 16), (46, 0), (60, -6), (70, 0)]
    while x < W:
        pts.append((x, base))
        if 80 < x < W - 120:
            for dx, dy in beat:
                pts.append((x + dx, base + dy))
            x += 70 + 150
        else:
            x += 40
    pts.append((W, base))
    d = "M" + " L".join(f"{px:.0f} {py:.0f}" for px, py in pts)
    css = css_common(H) + """
      @keyframes trace { from { stroke-dashoffset: 140; } to { stroke-dashoffset: -1000; } }
      .trace { stroke-dasharray: 140 1000; animation: trace 5s linear infinite; }"""
    return f"""{svg_open(W, H, "Thanks for stopping by", "Footer: a heartbeat trace runs across the card; text reads exit, thanks for stopping by.")}
  <defs>
    {defs_common()}
    <linearGradient id="edge" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".1" stop-color="#fff"/><stop offset=".9" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <mask id="fadeEdge"><rect width="{W}" height="{H}" fill="url(#edge)"/></mask>
    <linearGradient id="accentU" x1="0" y1="0" x2="{W}" y2="0" gradientUnits="userSpaceOnUse"><stop stop-color="{ACCENT}"/><stop offset=".48" stop-color="{CYAN}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
    {card_clip(W, H)}
    <style>{css}{reduced_motion(".trace { stroke-dasharray: none; stroke-opacity: .35; }")}
    </style>
  </defs>
  {frame(W, H)}
  <g mask="url(#fadeEdge)">
    <path d="{d}" fill="none" stroke="{MUTED}" stroke-opacity=".45" stroke-width="1.5"/>
    <path class="trace" pathLength="1000" d="{d}" fill="none" stroke="url(#accentU)" stroke-width="2" filter="url(#glow)"/>
  </g>
  <text x="{W / 2}" y="40" font-size="15" text-anchor="middle" xml:space="preserve"><tspan fill="{ACCENT}">$ </tspan><tspan fill="{TEXT}">exit</tspan><tspan fill="{MUTED}">  // {esc(FOOTER_TEXT)} · {VERSION}</tspan><tspan class="cursor" fill="{ACCENT}"> █</tspan></text>
  {overlay(W, H, beam=False)}
</svg>
"""


if __name__ == "__main__":
    write(BANNER, "hero.svg", hero())
    write(BANNER, "footer.svg", footer())
    write(IMGS, "focus.svg", focus())
    write(IMGS, "stack.svg", stack())
