#!/usr/bin/env python3
"""Build the static, animated SVG panels used by README.md.

    python src/scripts/build_static.py
        -> src/banner/hero.svg, src/banner/footer.svg   (full-width banners)
        -> src/imgs/{focus,stack,divider}.svg, src/imgs/certs/*.svg
    python src/scripts/build_static.py --live dist --out-dir dist
        -> dist/hero.svg with the live status bar (run by the workflow)

Edit the DATA section below (roles, focus areas, stack) and re-run. Pure stdlib.
All animation is CSS inside the SVG, which GitHub plays when the file is shown
through an <img> tag. JavaScript and web fonts are stripped there, so neither is used.
"""
import math
import os

from theme import (ACCENT, BG, BORDER, DIM, HAZE, MONO, MUTED, PANEL, SANS, SUBTLE, TEXT,
                   card_clip, css_common, defs_common, esc, frame, overlay,
                   reduced_motion, save_pair, text_w)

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

VERSION = "v3.4"


# ───────────────────────────── helpers ─────────────────────────────
def svg_open(w, h, title, desc):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d" font-family="{MONO}">\n'
            f'  <title id="t">{esc(title)}</title>\n  <desc id="d">{esc(desc)}</desc>')


def write(folder, name, body):
    save_pair(os.path.join(folder, name), body)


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


# ───────────────────────────── LIVE STATUS BAR ─────────────────────────────
def _ago_date(iso):
    import datetime as dt
    try:
        return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).strftime("%b %d").lower()
    except Exception:
        return "recently"


def _clip(t, n):
    return t if len(t) <= n else t[: max(n - 1, 1)].rstrip() + "…"


def status_segments(live):
    """(label, value) pairs; the post title is trimmed later to fit the bar."""
    seg = []
    if live.get("last_push_repo"):
        seg.append(("last push", f"{_ago_date(live['last_push_at'])} → {_clip(live['last_push_repo'], 30)}"))
    if live.get("streak_cur") is not None:
        seg.append(("streak", f"{live['streak_cur']}d · best {live['streak_long']}d"))
    post = live.get("latest_post")
    if post:
        seg.append(("latest post", post["title"]))
    return seg


def status_bar(live, W, y0):
    """tmux-style status line along the bottom of the hero."""
    x0, x1, y, h, fs = 36, W - 36, y0 + 4, 32, 13
    SEP = "  │  "
    upd = "updated " + (live.get("built_at", "")[11:16] or "--:--") + " UTC"
    start = x0 + 92
    limit = x1 - 14 - text_w(upd, fs) - 28
    segs = status_segments(live)
    if segs and segs[-1][0] == "latest post":
        used = sum(text_w(f"{l} {v}", fs) for l, v in segs[:-1]) + text_w(SEP, fs) * (len(segs) - 1)
        room = int((limit - start - used - text_w("latest post ", fs)) / (fs * .6))
        if room < 12:                         # not enough space: drop the post rather than show a stub
            segs = segs[:-1]
        else:
            segs[-1] = ("latest post", _clip(segs[-1][1], room))
    parts, x = [], start
    for i, (label, val) in enumerate(segs):
        d = 2.2 + i * .28
        sep = f'<tspan fill="{MUTED}">{SEP}</tspan>' if i else ""
        parts.append(f'<text class="fade" style="animation-delay:{d:.2f}s" x="{x:.1f}" y="{y + 21}" font-size="{fs}" xml:space="preserve">'
                     f'{sep}<tspan fill="{MUTED}">{esc(label)} </tspan><tspan fill="{TEXT}">{esc(val)}</tspan></text>')
        x += text_w((SEP if i else "") + f"{label} {val}", fs)
    return f"""
  <g>
    <rect x="{x0}" y="{y}" width="{x1 - x0}" height="{h}" rx="8" fill="{PANEL}" stroke="{BORDER}" stroke-width="1.2"/>
    <rect x="{x0 + 6}" y="{y + 6}" width="74" height="{h - 12}" rx="5" fill="{ACCENT}"/>
    <circle class="pulse" cx="{x0 + 19}" cy="{y + h / 2}" r="3.5" fill="{BG}"/>
    <text x="{x0 + 29}" y="{y + 21}" font-size="12" font-weight="700" fill="{BG}" letter-spacing="2">LIVE</text>
    {"".join(parts)}
    <text class="fade" style="animation-delay:3.2s" x="{x1 - 14}" y="{y + 21}" font-size="12" fill="{MUTED}" text-anchor="end" letter-spacing=".5">{esc(upd)}</text>
  </g>"""


# ───────────────────────────── NAME LETTERING ─────────────────────────────
# Original geometric capitals (heavy, extended, chamfered) drawn on a 44-unit grid, filled
# with a machined-plate texture. Real paths, so it looks the same in every browser:
# SVGs shown through <img> on GitHub can't load web fonts.
GLYPHS_44 = {
    "H": "M0 0H11V17H33V0H44V44H33V27H11V44H0Z",
    "A": "M10 0H34L44 10V44H33V30H11V44H0V10ZM11 11V20H33V11Z",
    "R": "M0 0H34L44 10V19L38 25L44 31V44H33V33L30 30H11V44H0ZM11 10V20H33V10Z",
    "S": "M10 0H44V11H11V17H34L44 27V34L34 44H0V33H33V27H10L0 17V10Z",
    "G": "M10 0H44V11H11V33H33V27H24V18H44V34L34 44H10L0 34V10Z",
    "V": "M0 0H11L22 31L33 0H44L28 44H16Z",
}
LETTER_W, LETTER_GAP, WORD_GAP = 44, 8, 22


def name_lettering(text, x, baseline, cap):
    """Returns (path_d, width): the whole name as one even-odd path."""
    import re as _re
    k = cap / 44
    out, cx = [], 0.0
    for ch in text.upper():
        if ch == " ":
            cx += WORD_GAP - LETTER_GAP
            continue
        d = GLYPHS_44[ch]
        # move every absolute coordinate pair into place
        cmds = _re.findall(r"[A-Za-z]|-?\d+(?:\.\d+)?", d)
        res, mode = [], None
        axis = 0
        for t in cmds:
            if t.isalpha():
                mode, axis = t, 0
                res.append(t)
                continue
            v = float(t)
            if mode == "H":
                v = x + (cx + v) * k
            elif mode == "V":
                v = baseline - cap + v * k
            else:                       # M / L pairs
                v = x + (cx + v) * k if axis % 2 == 0 else baseline - cap + v * k
                axis += 1
            res.append(f"{v:.2f}")
        out.append(" ".join(res))
        cx += LETTER_W + LETTER_GAP
    width = (cx - LETTER_GAP) * k
    return " ".join(out), width


def machined_texture(x, y, w, h, seed=11):
    """Procedural plate texture: recessed panels, circuit traces with pads, rivets."""
    import random as _r
    rnd = _r.Random(seed)
    g = lambda v, s=3: round(v / s) * s   # noqa: E731  (snap to a 3-unit grid)
    panels, traces, rivets = [], [], []
    for _ in range(46):
        pw, ph = rnd.choice([6, 9, 12, 15, 21]), rnd.choice([3, 6, 9, 12])
        px, py = g(x + rnd.uniform(-6, w)), g(y + rnd.uniform(-3, h))
        filled = rnd.random() < .45
        panels.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" '
                      + (f'fill="{BG}" fill-opacity=".38"/>' if filled else f'fill="none" stroke="{BG}" stroke-opacity=".75" stroke-width=".8"/>'))
    for _ in range(40):
        sx, sy = g(x + rnd.uniform(0, w)), g(y + rnd.uniform(0, h))
        pts = [(sx, sy)]
        for _ in range(rnd.choice([1, 2, 2, 3])):
            lx, ly = pts[-1]
            if rnd.random() < .5:
                pts.append((g(lx + rnd.choice([-1, 1]) * rnd.uniform(6, 20)), ly))
            else:
                pts.append((lx, g(ly + rnd.choice([-1, 1]) * rnd.uniform(4, 14))))
        d = "M" + " L".join(f"{a} {b}" for a, b in pts)
        traces.append(f'<path d="{d}" fill="none" stroke="{TEXT}" stroke-opacity=".42" stroke-width=".8"/>'
                      f'<circle cx="{pts[-1][0]}" cy="{pts[-1][1]}" r="1.1" fill="{TEXT}" fill-opacity=".75"/>')
    for _ in range(36):
        rivets.append(f'<circle cx="{g(x + rnd.uniform(0, w))}" cy="{g(y + rnd.uniform(0, h))}" r=".9" fill="{BG}" fill-opacity=".8"/>')
    # a few long machined seams across the letters
    seams = "".join(f'<path d="M{x - 4} {y + h * f:.1f}H{x + w + 4}" stroke="{BG}" stroke-opacity=".55" stroke-width=".9"/>'
                    for f in (.34, .62, .86))
    return "".join(panels) + seams + "".join(traces) + "".join(rivets)


# ───────────────────────────── HERO ─────────────────────────────
def hero(live=None):
    """live: optional dict from the workflow (see build_stats.py live.json) — adds the
    tmux-style status bar along the bottom. Without it the hero is the static banner."""
    W, H0 = 1200, 420
    H = H0 + (50 if live else 0)
    wx, wy, ww, wh = 36, 36, 720, 348          # terminal window
    tx = wx + 32                                # text x
    t = Typer()
    css = [css_common(H), "@keyframes fadeOut { to { opacity: 0; } }"]
    hero_defs = []

    body = []
    # ── perspective grid floor: lines rush from the horizon toward the viewer ──
    hz, vpx = 290, 600
    floor_lines = "".join(
        f'<path d="M{vpx} {hz}L{vpx + k * 150} {H + 40}"/>' for k in range(-9, 10))
    n_h, fdur = 7, 5.6
    moving = "".join(
        f'<path class="flr" style="animation-delay:{-k * fdur / n_h:.2f}s" d="M0 {hz}H{W}"/>' for k in range(n_h))
    css.append(f"""
      @keyframes floorRun {{ from {{ transform: translateY(0); }} to {{ transform: translateY({H - hz + 10}px); }} }}
      .flr {{ animation: floorRun {fdur}s cubic-bezier(.55,0,.85,.4) infinite; }}""")
    body.append(f"""
  <g clip-path="url(#card)" mask="url(#floorFade)" fill="none" stroke="{ACCENT}" stroke-opacity=".16" stroke-width="1">
    {floor_lines}{moving}
    <path d="M0 {hz}H{W}" stroke-opacity=".3"/>
  </g>""")

    # window chrome
    body.append(f"""
  <g>
    <rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="14" fill="{PANEL}" stroke="{BORDER}" stroke-width="1.5"/>
    <path d="M{wx} {wy + 38}H{wx + ww}" stroke="{BORDER}" stroke-width="1.5"/>
    <circle cx="{wx + 22}" cy="{wy + 19}" r="6" fill="{MUTED}" fill-opacity=".55"/>
    <circle cx="{wx + 42}" cy="{wy + 19}" r="6" fill="{MUTED}" fill-opacity=".55"/>
    <circle cx="{wx + 62}" cy="{wy + 19}" r="6" fill="{MUTED}" fill-opacity=".55"/>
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
    # scramble → resolve, left to right, then the glowing name (with glitch layers) takes over
    import random
    rnd = random.Random(7)
    junk = "#$%&@*!?<>/=+0123456789ABCDEFX"
    n_fr, t0, dt = 12, 1.0, .07
    frames = []
    CAP = 42                                        # matches the old 58px name's height
    name_d, name_w = name_lettering(NAME, tx - 2, 174, CAP)
    disp = NAME.upper()
    ls = name_w / len(disp) - 58 * .6               # spread the scramble to the lettering's width
    letters = [i for i, ch in enumerate(disp) if ch != " "]
    for k in range(n_fr):
        solved = set(letters[: round(len(letters) * k / n_fr)])
        spans = "".join(
            ch if ch == " " else
            (f'<tspan fill="{ACCENT}">{esc(ch)}</tspan>' if i in solved
             else f'<tspan fill="{TEXT}" fill-opacity=".55">{esc(rnd.choice(junk))}</tspan>')
            for i, ch in enumerate(disp))
        frames.append(f'<text class="dec" style="animation-delay:{t0 + k * dt:.2f}s" x="{tx - 2}" y="174" '
                      f'font-size="58" font-weight="700" letter-spacing="{ls:.1f}" xml:space="preserve">{spans}</text>')
    reveal_at = t0 + n_fr * dt
    css.append(f"""
      @keyframes decOn {{ 0%, 100% {{ opacity: 1; }} }}
      .dec {{ opacity: 0; animation: decOn {dt}s steps(1); }}
      .reveal {{ opacity: 0; animation: fade .12s linear {reveal_at:.2f}s forwards; }}
      @keyframes sheen {{ 0% {{ transform: translateX(-160px); }} 22%, 100% {{ transform: translateX({name_w + 160:.0f}px); }} }}
      .sheen {{ animation: sheen 6.5s cubic-bezier(.4,0,.2,1) {reveal_at + .3:.2f}s infinite; }}""")
    ny0 = 174 - CAP
    hero_defs.append(f"""
    <path id="nameGlyphs" fill-rule="evenodd" d="{name_d}"/>
    <clipPath id="nameClip"><use href="#nameGlyphs"/></clipPath>
    <linearGradient id="nameFill" x1="0" y1="{ny0}" x2="0" y2="174" gradientUnits="userSpaceOnUse">
      <stop stop-color="{ACCENT}"/><stop offset=".55" stop-color="{ACCENT}" stop-opacity="0.820"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0.500"/>
    </linearGradient>
    <linearGradient id="nameHi" x1="0" y1="{ny0}" x2="0" y2="174" gradientUnits="userSpaceOnUse">
      <stop stop-color="#fff" stop-opacity="0.501"/><stop offset=".42" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="nameSheen" x1="0" x2="1"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>""")
    tex = machined_texture(tx - 2, ny0, name_w, CAP)
    lines.append(f"""
    {"".join(frames)}
    <g class="reveal">
      <use href="#nameGlyphs" fill="{ACCENT}" opacity="0.450" filter="url(#softglow)"/>
      <g clip-path="url(#nameClip)">
        <rect x="{tx - 6}" y="{ny0 - 2}" width="{name_w + 8:.0f}" height="{CAP + 4}" fill="{BG}"/>
        <rect x="{tx - 6}" y="{ny0 - 2}" width="{name_w + 8:.0f}" height="{CAP + 4}" fill="url(#nameFill)"/>
        {tex}
        <rect x="{tx - 6}" y="{ny0 - 2}" width="{name_w + 8:.0f}" height="{CAP + 4}" fill="url(#nameHi)"/>
        <rect class="sheen" x="{tx - 120}" y="{ny0 - 4}" width="70" height="{CAP + 8}" fill="url(#nameSheen)" transform="skewX(-18)"/>
      </g>
      <use href="#nameGlyphs" fill="none" stroke="{TEXT}" stroke-opacity=".55" stroke-width=".9"/>
      <use class="gA" href="#nameGlyphs" fill="{TEXT}" fill-opacity=".7"/>
      <use class="gB" href="#nameGlyphs" fill="{ACCENT}" fill-opacity=".5"/>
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
      <text x="{tx}" y="262" font-size="26" font-weight="600" xml:space="preserve"><tspan fill="{ACCENT}">&gt; </tspan><tspan fill="{TEXT}">{esc(r)}</tspan></text>
      <g class="rt{i} cover">
        <rect x="{tx}" y="234" width="760" height="38" fill="{PANEL}"/>
        <rect class="cursor" x="{tx + 1}" y="239" width="14" height="29" fill="{ACCENT}"/>
      </g>
    </g>""")
    lines.append("".join(role_svg))
    # 5 — tagline (comment style)
    lines.append(f"""
    <text class="fade" style="animation-delay:3.4s" x="{tx}" y="306" font-size="19" xml:space="preserve"><tspan fill="{MUTED}"># </tspan><tspan fill="{TEXT}">{esc(TAGLINE[0])}</tspan><tspan fill="{ACCENT}">{esc(TAGLINE[1])}</tspan></text>""")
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
      <rect class="bar" x="{bx + 3}" y="341" width="164" height="10" rx="2" fill="{ACCENT}"/>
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
        f'<circle r="{R}" fill="none" stroke="{ACCENT}" stroke-width="2" stroke-opacity=".75"/>' + \
        f'<circle r="{R + 18}" fill="none" stroke="{ACCENT}" stroke-opacity=".08"/>'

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
        blips.append(f'<circle class="blip" style="animation-delay:{delay:.2f}s" cx="{bx_:.1f}" cy="{by_:.1f}" r="4" fill="{ACCENT}" filter="url(#glow)"/>')
    # threat: detected (white, blinking) on one sweep, neutralised (green burst) on the next
    ta, trf, cyc = 72, .58, 2 * period
    tbx, tby = R * trf * math.cos(math.radians(ta)), R * trf * math.sin(math.radians(ta))
    tdel = ta / 360 * period - cyc
    blink = " ".join(f"{p}% {{ opacity: {1 if j % 2 == 0 else .3}; }}" for j, p in enumerate(range(0, 50, 6)))
    css.append(f"""
      .thr {{ opacity: 0; animation-duration: {cyc}s; animation-iteration-count: infinite; animation-delay: {tdel:.2f}s; }}
      .thr.sc {{ transform-box: fill-box; transform-origin: center; }}
      @keyframes thrW {{ {blink} 49.9% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      @keyframes thrWr {{ 0% {{ opacity: .9; transform: scale(.6); }} 22% {{ opacity: 0; transform: scale(3.2); }} 100% {{ opacity: 0; transform: scale(3.2); }} }}
      @keyframes thrG {{ 0%, 49.9% {{ opacity: 0; transform: scale(1); }} 50% {{ opacity: 1; transform: scale(2); }} 60% {{ opacity: 1; transform: scale(1); }} 82%, 100% {{ opacity: 0; transform: scale(1); }} }}
      @keyframes thrGr {{ 0%, 49.9% {{ opacity: 0; transform: scale(.6); }} 50% {{ opacity: .9; transform: scale(.6); }} 70%, 100% {{ opacity: 0; transform: scale(3.4); }} }}
      @keyframes thrLw {{ 0%, 46% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      @keyframes thrLg {{ 0%, 49.9% {{ opacity: 0; }} 52%, 78% {{ opacity: 1; }} 84%, 100% {{ opacity: 0; }} }}""")
    threat = f"""
    <g>
      <circle class="thr sc" style="animation-name:thrWr" cx="{tbx:.1f}" cy="{tby:.1f}" r="5" fill="none" stroke="{TEXT}" stroke-width="1.5"/>
      <circle class="thr" style="animation-name:thrW" cx="{tbx:.1f}" cy="{tby:.1f}" r="4.5" fill="{TEXT}"/>
      <circle class="thr sc" style="animation-name:thrGr" cx="{tbx:.1f}" cy="{tby:.1f}" r="5" fill="none" stroke="{ACCENT}" stroke-width="1.5"/>
      <circle class="thr sc" style="animation-name:thrG" cx="{tbx:.1f}" cy="{tby:.1f}" r="4.5" fill="{ACCENT}" filter="url(#glow)"/>
      <text class="thr" style="animation-name:thrLw" x="{tbx + 11:.1f}" y="{tby + 4:.1f}" font-size="10" letter-spacing="1.5" fill="{TEXT}">THREAT</text>
      <text class="thr" style="animation-name:thrLg" x="{tbx + 11:.1f}" y="{tby + 4:.1f}" font-size="10" letter-spacing="1.5" fill="{ACCENT}">BLOCKED ✓</text>
    </g>"""
    lbl = RADAR_LABELS
    dg = round((R + 12) * .7071)
    body.append(f"""
  <g transform="translate({cx} {cy})">
    <circle r="{R + 40}" fill="url(#halo)"/>
    {rings}{ticks}
    <path d="M{-R} 0H{R}M0 {-R}V{R}" stroke="{ACCENT}" stroke-opacity=".14" stroke-dasharray="2 6"/>
    <circle class="ring" r="0" fill="none" stroke="{ACCENT}" stroke-opacity=".6"/>
    <g class="sweep">{"".join(slices)}<path d="M0 0H{R}" stroke="{ACCENT}" stroke-width="2" stroke-opacity=".9"/></g>
    {"".join(blips)}{threat}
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
  <text x="{cx}" y="{H0 - 22}" font-size="13" letter-spacing="2" fill="{MUTED}" text-anchor="middle"><tspan fill="{ACCENT}" class="pulse">● </tspan>{esc(HERO_CAPTION)}</text>""")

    if live:
        body.append(status_bar(live, W, H0))

    extra = (".cover { display: none; } .role { opacity: 0 !important; } .r0 { opacity: 1 !important; } "
             ".gA, .gB { display: none; } .blip { opacity: .7; } .ring { display: none; } "
             ".reveal { opacity: 1 !important; } .flr { display: none; } .sheen { display: none; }")
    desc = ("Animated terminal banner: whoami decrypts to harsha g v; roles rotate through " + ", ".join(ROLES)
            + "; a radar scope sweeps identity, cloud, appsec and AI / IR quadrants and blocks a threat.")
    if live:
        desc += " Live status: " + "; ".join(f"{l} {v}" for l, v in status_segments(live)) + "."
    return f"""{svg_open(W, H, f"> hello, {NAME} here", desc)}
  <defs>
    {defs_common()}
    {card_clip(W, H, 20)}
    <clipPath id="win"><rect x="{wx}" y="{wy + 39}" width="{ww}" height="{wh - 40}" rx="12"/></clipPath>
    <linearGradient id="floorFadeG" x1="0" y1="{hz}" x2="0" y2="{H}" gradientUnits="userSpaceOnUse"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".45" stop-color="#fff" stop-opacity=".7"/><stop offset="1" stop-color="#fff"/></linearGradient>
    <mask id="floorFade"><rect width="{W}" height="{H}" fill="url(#floorFadeG)"/></mask>{"".join(hero_defs)}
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


# Per-topic micro-animations layered on top of each icon (icon coordinates).
# Transient marks start at opacity 0, so with reduced motion they simply vanish.
MICRO_CSS = """
      .mx { opacity: 0; }
      @keyframes hookIn { 0% { transform: translate(var(--x), var(--y)); opacity: 0; } 12% { opacity: 1; }
                          45% { transform: translate(0, 0); opacity: 1; } 52%, 100% { transform: translate(0, 0); opacity: 0; } }
      .hook { animation: hookIn 2.4s cubic-bezier(.5,0,.3,1) infinite; }
      @keyframes ripple { 0% { transform: scale(1); opacity: .9; } 100% { transform: scale(3); opacity: 0; } }
      .rip { transform-box: fill-box; transform-origin: center; animation: ripple 2.4s ease-out infinite; }
      @keyframes hop { 0%, 100% { transform: translate(0px, -14px); } 30% { transform: translate(-14px, 10px); }
                       63% { transform: translate(14px, 10px); } }
      .msg { opacity: 1; animation: hop 3s cubic-bezier(.6,0,.4,1) infinite; }
      @keyframes flip { 0%, 100% { opacity: 0; } 50% { opacity: 1; } }
      .bit { animation: flip 1.4s steps(1) infinite; }
      @keyframes sweepY { 0% { transform: translateY(0); opacity: 0; } 15% { opacity: .9; } 85% { opacity: .9; } 100% { transform: translateY(19px); opacity: 0; } }
      .lockscan { animation: sweepY 2.2s ease-in-out infinite; }
      @keyframes verify { 0%, 100% { opacity: 0; } 12%, 30% { opacity: .85; } }
      .blk { animation: verify 2.7s ease-out infinite; }
      @keyframes linkPulse { 0%, 100% { opacity: .25; } 20% { opacity: 1; } }
      .lnk { animation: linkPulse 2.7s ease-out infinite; }"""

MICRO = {
    # packets ride the three hook lines into the kernel, which ripples on arrival
    "ebpf": """<g fill="{t}" stroke="none">
        <circle class="mx hook" r="2.3" style="--x:0px;--y:-18px"/>
        <circle class="mx hook" r="2.3" style="--x:15.6px;--y:9px;animation-delay:.8s"/>
        <circle class="mx hook" r="2.3" style="--x:-15.6px;--y:9px;animation-delay:1.6s"/></g>
      <circle class="mx rip" r="4.5" style="animation-delay:1.08s"/>""",
    # a message hops agent to agent; the orchestrator ripples each lap
    "agent": """<circle class="mx msg" r="2.6" fill="{t}" stroke="none"/>
      <circle class="mx rip" r="5" style="animation-duration:3s"/>""",
    # bits flip under encryption while a scan line passes through the lock
    "lock": """<g fill="{t}" stroke="none">
        <circle class="mx bit" cx="-6" cy="4" r="1.7"/><circle class="mx bit" cx="0" cy="4" r="1.7" style="animation-delay:-.5s"/>
        <circle class="mx bit" cx="6" cy="4" r="1.7" style="animation-delay:-1s"/><circle class="mx bit" cx="-6" cy="11" r="1.7" style="animation-delay:-.8s"/>
        <circle class="mx bit" cx="0" cy="11" r="1.7" style="animation-delay:-.2s"/><circle class="mx bit" cx="6" cy="11" r="1.7" style="animation-delay:-1.2s"/></g>
      <path class="mx lockscan" d="M-11 -1H11" stroke="{t}" stroke-width="1.2"/>""",
    # blocks verify left to right, links light up as the hash propagates
    "chain": """<g fill="{a}" stroke="none">
        <rect class="mx blk" x="-21" y="-7" width="12" height="14" rx="3"/>
        <rect class="mx blk" x="-6" y="-7" width="12" height="14" rx="3" style="animation-delay:.35s"/>
        <rect class="mx blk" x="9" y="-7" width="12" height="14" rx="3" style="animation-delay:.7s"/></g>
      <path class="mx lnk" d="M-9 0H-6" stroke="{t}" stroke-width="2" style="animation-delay:.2s"/>
      <path class="mx lnk" d="M6 0H9" stroke="{t}" stroke-width="2" style="animation-delay:.55s"/>""",
}


def focus():
    W, H = 1000, 196
    m, g = 0, 16
    cw = (W - 2 * m - 3 * g) / 4
    ch = H - 24
    css = [css_common(H), """
      @keyframes orbit { to { transform: rotate(360deg); } }
      .orb { animation: orbit 14s linear infinite; transform-origin: 0 0; }""", MICRO_CSS]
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
      <g class="orb" style="animation-delay:-{i * 3}s"><circle cx="27" cy="0" r="2.4" fill="{TEXT}" stroke="none"/></g>
      {ICONS[icon].format(a=ACCENT)}
      {MICRO[icon].format(a=ACCENT, t=TEXT)}
    </g>
    <text x="{x + 88}" y="{y + 84}" font-size="21" font-weight="700" fill="{TEXT}">{esc(title)}</text>
    <text x="{x + 24}" y="{y + 130}" font-size="14" fill="{SUBTLE}">{esc(sub)}</text>
    <svg x="{x + 24}" y="{y + ch - 24}" width="{track_w:.0f}" height="4" overflow="hidden">
      <rect width="100%" height="4" rx="2" fill="{DIM}"/>
      <rect class="seek s{i}" width="60" height="4" rx="2" fill="{ACCENT}"/>
    </svg>
  </g>""")
    return f"""{svg_open(W, H, "Currently exploring", "Four focus areas: " + "; ".join(f"{t} — {s}" for t, s, _ in FOCUS) + ".")}
  <defs>
    {defs_common()}
    <style>{"".join(css)}{reduced_motion(".seek { transform: translateX(0); } .orb { display: none; }")}
    </style>
  </defs>{"".join(cards)}
</svg>
"""


# ───────────────────────────── STACK ─────────────────────────────
SCAN_START, SCAN_ROW, SCAN_CHIP, SCAN_CYCLE = 3.0, .45, .045, 10.0


def stack():
    """Tool inventory; every few seconds an 'inventory scan' lights each row's chips in turn."""
    W = 1000
    pad, label_w = 28, 268
    fs, chip_h, gx, gy = 15, 32, 9, 10
    chip_x0, chip_max = pad + label_w, W - pad
    rows, y = [], 74
    css = [f"""
      @keyframes lit {{ 0% {{ opacity: 0; }} 3% {{ opacity: 1; }} 11% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}
      .lit {{ opacity: 0; animation: lit {SCAN_CYCLE}s ease-out infinite; }}"""]
    k = 0
    for ri, (label, items) in enumerate(STACK):
        x, row_y = chip_x0, y
        chips = []
        for j, it in enumerate(items):
            cw = text_w(it, fs) + 34
            if x + cw > chip_max:
                x, row_y = chip_x0, row_y + chip_h + gy
            d = .25 + ri * .16 + j * .035
            lit = SCAN_START + ri * SCAN_ROW + j * SCAN_CHIP
            chips.append(f"""
      <g class="fade" style="animation-delay:{d:.2f}s"><rect x="{x:.1f}" y="{row_y}" width="{cw:.1f}" height="{chip_h}" rx="8" fill="{PANEL}" stroke="{BORDER}" stroke-width="1.2"/><rect class="lit" style="animation-delay:{lit:.2f}s" x="{x:.1f}" y="{row_y}" width="{cw:.1f}" height="{chip_h}" rx="8" fill="{ACCENT}" fill-opacity=".1" stroke="{ACCENT}" stroke-width="1.4"/><circle cx="{x + 14:.1f}" cy="{row_y + chip_h / 2}" r="3" fill="{ACCENT}"/><text x="{x + 24:.1f}" y="{row_y + chip_h / 2 + fs * .35:.1f}" font-size="{fs}" fill="{TEXT}">{esc(it)}</text></g>""")
            x += cw + gx
            k += 1
        block_h = row_y + chip_h - y
        rows.append(f"""
    <g>
      <text class="fade" style="animation-delay:{.2 + ri * .16:.2f}s" x="{pad}" y="{y + 21}" font-size="13" font-weight="700" fill="{ACCENT}" letter-spacing="1.5"><tspan fill="{MUTED}">{ri + 1:02d}  </tspan>{esc(label.upper())}</text>
      <text class="lit" style="animation-delay:{SCAN_START + ri * SCAN_ROW:.2f}s" x="{pad - 14}" y="{y + 21}" font-size="13" fill="{ACCENT}">▸</text>{"".join(chips)}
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


# ───────────────────────────── SECTION DIVIDER ─────────────────────────────
def divider():
    """Thin rule under each ~/heading: draws itself in, then a packet travels along it."""
    W, H, y = 1000, 16, 8
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="section divider">
  <defs>
    <linearGradient id="pkt" x1="0" x2="1"><stop stop-color="{ACCENT}" stop-opacity="0"/><stop offset="1" stop-color="{ACCENT}"/></linearGradient>
    <filter id="g" x="-50%" y="-300%" width="200%" height="700%"><feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <style>
      @keyframes drawX {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
      .rule {{ transform-box: fill-box; transform-origin: 0 50%; animation: drawX 1.1s cubic-bezier(.6,0,.2,1) .1s both; }}
      @keyframes travel {{ 0% {{ transform: translateX(0); opacity: 0; }} 6% {{ opacity: 1; }} 55% {{ opacity: 1; }} 62%, 100% {{ transform: translateX({W - 60}px); opacity: 0; }} }}
      .pkt {{ opacity: 0; animation: travel 7s cubic-bezier(.45,0,.55,1) 1.3s infinite; }}
      @keyframes pulse {{ 0%, 100% {{ opacity: .35; }} 50% {{ opacity: 1; }} }}
      .node {{ animation: pulse 2.4s ease-in-out infinite; }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} .pkt {{ display: none; }} }}
    </style>
  </defs>
  <path d="M14 {y}H{W}" stroke="{BORDER}" stroke-width="1.5"/>
  <path class="rule" d="M14 {y}H{W * .38:.0f}" stroke="{ACCENT}" stroke-width="1.5" stroke-opacity=".55"/>
  <circle class="node" cx="5" cy="{y}" r="3.5" fill="{ACCENT}"/>
  <rect class="pkt" x="14" y="{y - 1.5}" width="46" height="3" rx="1.5" fill="url(#pkt)" filter="url(#g)"/>
</svg>
"""


# ───────────────────────────── CREDENTIAL TILES ─────────────────────────────
# One small tile per credential, placed inside the existing credentials table.
# Separate files so each can have its own stagger and its own link in the README.
CERTS = [  # (file slug, glyph) — order matches the README table
    ("aws-security", "cloud"), ("aws-sa-pro", "cloud"), ("aws-devops-pro", "cloud"),
    ("cks", "wheel"), ("cka", "wheel"), ("kcna", "wheel"),
    ("isc2-cc", "shield"), ("csm", "loop"), ("cspo", "loop"),
]


def _wheel():
    spokes = "".join(
        f"M{12 + 3.2 * math.cos(math.radians(a)):.2f} {12 + 3.2 * math.sin(math.radians(a)):.2f}"
        f"L{12 + 8.6 * math.cos(math.radians(a)):.2f} {12 + 8.6 * math.sin(math.radians(a)):.2f}"
        for a in range(-90, 270, 360 // 7))
    hept = "M" + " L".join(
        f"{12 + 10.4 * math.cos(math.radians(a)):.2f} {12 + 10.4 * math.sin(math.radians(a)):.2f}"
        for a in range(-90, 270, 360 // 7)) + "Z"
    return [hept, spokes, "M15.2 12a3.2 3.2 0 1 1-6.4 0a3.2 3.2 0 1 1 6.4 0"]


GLYPHS = {
    "cloud": ["M6.5 19a4.5 4.5 0 0 1-.42-8.98A6 6 0 0 1 17.7 8.6 4.5 4.5 0 0 1 18 19H6.5z"],
    "wheel": _wheel(),
    "shield": ["M12 2l8 3.2V11c0 5-3.4 9.3-8 11-4.6-1.7-8-6-8-11V5.2z", "M12 7v9M8 11.5h8"],
    "loop": ["M19 12a7 7 0 1 1-2.05-4.95", "M17.2 3.2v4.2H13"],
}


def cert_tile(i, glyph):
    d = .15 + i * .12
    paths = "".join(
        f'<path class="draw" pathLength="100" style="animation-delay:{d + k * .15:.2f}s" d="{p}"/>'
        for k, p in enumerate(GLYPHS[glyph]))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="56" height="56" viewBox="0 0 56 56" role="img" aria-label="verified credential">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{BG}"/><stop offset="1" stop-color="{PANEL}"/></linearGradient>
    <style>
      @keyframes draw {{ from {{ stroke-dashoffset: 100; }} to {{ stroke-dashoffset: 0; }} }}
      .draw {{ stroke-dasharray: 100; animation: draw .8s cubic-bezier(.6,0,.2,1) both; }}
      @keyframes pop {{ 0% {{ transform: scale(0); }} 70% {{ transform: scale(1.18); }} 100% {{ transform: scale(1); }} }}
      .badge {{ transform-box: fill-box; transform-origin: center; animation: pop .45s cubic-bezier(.3,1.4,.5,1) {d + .75:.2f}s both; }}
      .tick {{ animation-delay: {d + 1.0:.2f}s; animation-duration: .35s; }}
      @keyframes glint {{ 0%, 80%, 100% {{ opacity: 0; }} 88% {{ opacity: .55; }} }}
      .glint {{ animation: glint 6s ease-in-out {d + 1.6:.2f}s infinite; opacity: 0; }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
    </style>
  </defs>
  <rect x="1" y="1" width="54" height="54" rx="13" fill="url(#bg)" stroke="{BORDER}" stroke-width="1.5"/>
  <rect class="glint" x="1" y="1" width="54" height="54" rx="13" fill="none" stroke="{ACCENT}" stroke-width="1.5"/>
  <g transform="translate(13 12) scale(1.15)" fill="none" stroke="{ACCENT}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{paths}</g>
  <g class="badge">
    <circle cx="44" cy="44" r="9" fill="{ACCENT}" stroke="{BG}" stroke-width="2.5"/>
    <path class="draw tick" pathLength="100" d="M40 44.2l2.8 2.8 5.2-5.6" fill="none" stroke="{BG}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
</svg>
"""


# ───────────────────────────── FOOTER ─────────────────────────────
def footer():
    """Closing banner in the style of the original hero: white + green headline,
    slate tag lines, and the shield emblem with signal nodes and expanding ripples."""
    W, H = 1200, 310
    lx = 70
    ex, ey = 1000, 155                      # emblem centre
    css = css_common(H) + f"""
      .orbit  {{ animation: spin 18s linear infinite; transform-origin: 0 0; }}
      @keyframes signal {{ to {{ stroke-dashoffset: -36; }} }}
      .signal {{ stroke-dasharray: 7 11; animation: signal 2.6s linear infinite; }}
      .signal.rev {{ animation-direction: reverse; }}
      @keyframes ripple {{ from {{ transform: scale(.55); opacity: .55; }} to {{ transform: scale(2.1); opacity: 0; }} }}
      .ripple {{ transform-box: fill-box; transform-origin: center; animation: ripple 3.6s cubic-bezier(.2,.6,.3,1) infinite; opacity: 0; }}
      .d1 {{ animation-delay: .7s; }} .d2 {{ animation-delay: 1.4s; }} .d3 {{ animation-delay: 2.1s; }} .r2 {{ animation-delay: 1.8s; }}"""
    nodes, signals = "", ""
    for i, (nx, ny) in enumerate([(-116, -42), (116, -42), (-118, 52), (118, 52)]):
        d = ("", " d1", " d2", " d3")[i]
        nodes += f'<circle class="pulse{d}" cx="{nx}" cy="{ny}" r="7" fill="{BG}" stroke="{ACCENT}" stroke-width="1.5"/>'
        sx = 1 if nx > 0 else -1
        x1, y1 = nx - sx * 7, ny + (3 if ny < 0 else -3)
        x2, y2 = sx * 60, (-24 if ny < 0 else 27)
        signals += f'<path class="signal{" rev" if nx > 0 else ""}" d="M{x1} {y1} L{x2} {y2}"/>'
    ticks = "".join(f'<circle cx="{x}" cy="{y}" r="2.5"/>' for x, y in [(0, -122), (122, 0), (0, 122), (-122, 0)])
    return f"""{svg_open(W, H, "Thanks for stopping by", "Closing banner: Harsha G V, cloud and cybersecurity. Thanks for stopping by. Let's secure what's next. Cloud security, DevSecOps, AppSec, AI security. harshagv.me. Cloud. Cyber. Enigma.")}
  <defs>
    {defs_common()}
    {card_clip(W, H, 24)}
    <style>{css}{reduced_motion(".ripple { display: none; } .pulse { opacity: 1; }")}
    </style>
  </defs>
  {frame(W, H, 24)}
  <circle cx="{ex}" cy="{ey}" r="190" fill="url(#halo)"/>

  <g>
    <text class="fade" style="animation-delay:.1s" x="{lx}" y="58" font-size="14" font-weight="700" fill="{ACCENT}" letter-spacing="3.5">HARSHA G V / CLOUD &amp; CYBERSECURITY</text>
    <text class="fade" style="animation-delay:.3s" x="{lx}" y="122" font-family="{SANS}" font-size="46" font-weight="750" fill="{TEXT}" letter-spacing="-1.5">Thanks for stopping by.</text>
    <text class="fade" style="animation-delay:.5s" x="{lx}" y="176" font-family="{SANS}" font-size="46" font-weight="750" fill="{ACCENT}" letter-spacing="-1.5">Let’s secure what’s next.</text>
    <text class="fade" style="animation-delay:.7s" x="{lx}" y="224" font-size="13" fill="{SUBTLE}" letter-spacing="2">CLOUD SECURITY · DEVSECOPS · APPSEC · AI SECURITY</text>
    <text class="fade" style="animation-delay:.85s" x="{lx}" y="254" font-size="12" fill="{MUTED}" letter-spacing="1.6">→ HARSHAGV.ME  //  {esc(VERSION.upper())}</text>
    <text class="fade" style="animation-delay:1s" x="{lx}" y="280" font-size="11" fill="{ACCENT}" letter-spacing="2.2">CLOUD. CYBER. ENIGMA.<tspan class="cursor"> █</tspan></text>
  </g>

  <g transform="translate({ex} {ey})" fill="none">
    <circle r="150" stroke="{HAZE}" stroke-opacity=".08"/>
    <circle r="122" stroke="{ACCENT}" stroke-opacity=".12"/>
    <circle class="ripple" r="58" stroke="{ACCENT}" stroke-width="1.5"/>
    <circle class="ripple r2" r="58" stroke="{ACCENT}" stroke-width="1.5"/>
    <g class="orbit"><circle r="105" stroke="{ACCENT}" stroke-opacity=".42" stroke-dasharray="5 9"/></g>
    <circle r="72" stroke="{ACCENT}" stroke-width="2" stroke-opacity=".72"/>
    <circle class="pulse" r="43" fill="#07151A" stroke="{ACCENT}" stroke-width="2"/>
    <circle r="25" fill="{ACCENT}" fill-opacity=".12" stroke="{ACCENT}" stroke-opacity=".8"/>
    <path d="M0 -32 L23 -23 V-6 C23 12 11 26 0 31 C-11 26 -23 12 -23 -6 V-23 Z" fill="#061017" stroke="{ACCENT}" stroke-width="2"/>
    <path d="M-9 -2 L-2 5 L11 -12" stroke="{ACCENT}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
    <g stroke="{ACCENT}" stroke-opacity=".45" stroke-width="1.5">{signals}</g>
    {nodes}
    <g fill="{ACCENT}">{ticks}</g>
  </g>
  {overlay(W, H, 24)}
</svg>
"""


def load_live(d):
    """live.json from build_stats.py + posts.json from build_writing.py (both optional)."""
    import json
    live = {}
    for name in ("live.json", "posts.json"):
        path = os.path.join(d, name)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            if name == "posts.json":
                live["latest_post"] = data[0] if data else None
            else:
                live.update(data)
    return live


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--live", metavar="DIR",
                    help="workflow mode: read DIR/live.json (+ posts.json) and write only the live hero to --out-dir")
    ap.add_argument("--out-dir", default="dist")
    a = ap.parse_args()
    if a.live:
        write(a.out_dir, "hero.svg", hero(load_live(a.live) or None))
    else:
        write(BANNER, "hero.svg", hero())
        write(BANNER, "footer.svg", footer())
        write(IMGS, "focus.svg", focus())
        write(IMGS, "stack.svg", stack())
        write(IMGS, "divider.svg", divider())
        for i, (slug, glyph) in enumerate(CERTS):
            write(os.path.join(IMGS, "certs"), f"{slug}.svg", cert_tile(i, glyph))
