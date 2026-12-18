#!/usr/bin/env python3
"""Agentic AI project cards for the README, in three designs:

    A  mission cards   one rich card per project: pitch on the left, agent pipeline on the right
    B  dossier rows    one compact row per project: agents as chips ending in a sign-off chip
    C  control plane   one card: both systems as lanes merging into a single human sign-off gate

    python src/scripts/build_projects.py --sample --out-dir /tmp/prev    # offline preview
Called from build_stats.py in the workflow, so every card also carries live repo activity
(latest commit, commit count) from the GitHub API. If that call fails, the cards are still
written, just without the live line. Edit PROJECTS below to change the content. Pure stdlib.
"""
import argparse
import datetime as dt
import json
import math
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from theme import (ACCENT, BG, BORDER, MONO, MUTED, PANEL, SANS, SUBTLE,  # noqa: E402
                   TEXT, card_clip, css_common, defs_common, esc, frame, overlay,
                   reduced_motion, save_pair)

# ───────────────────────────── DATA ─────────────────────────────
# Stable facts only; anything that changes daily comes from the live fetch.
PROJECTS = [
    {
        "key": "patchwarden", "name": "Patchwarden", "repo": "harshagv/patchwarden",
        "site": "https://patchwarden.harshagv.me",
        "tagline": "A warden for every PHP site you look after.",
        "pitch": "Finds, fixes and watches every PHP site exposed to PHP2Shell, without ever asking for a password.",
        "domain": "PHP2SHELL · CVE-2026-109618/9 · CVSS 9.2",
        "status": "PREVIEW",
        "agents": ["Scanner", "Patch", "Watchdog", "Migration", "WP Guard"],
        "gate": "owner approves", "guard": "auto-rollback",
        "facts": ["5 agents", "self-hosted", "zero passwords", "MIT"],
        "rules": ["backup before every change", "auto-rollback", "no AI guessing"],
        "icon": "shield",
    },
    {
        "key": "artex-mirage", "name": "ARTEX Mirage", "repo": "harshagv/artex-mirage",
        "site": "https://artex-mirage.harshagv.me",
        "tagline": "Deceive. Detect. Challenge. Harden.",
        "pitch": "Autonomous cyber deception and adversarial security validation: honeypots, simulated attacks on an isolated ARTEX lab, and defences it hardens itself.",
        "domain": "CYBER DECEPTION · ADVERSARIAL VALIDATION",
        "status": "IN BUILD",
        "agents": ["Honeypot", "Research", "QA", "Remediation", "QA re-check"],
        "gate_title": "INDEPENDENT QA", "gate": "no team grades itself", "stamp": "VERIFIED",
        "guard": "isolated networks",
        "facts": ["8 emulators", "3 isolated teams", "hash-chained evidence", "Go"],
        "rules": ["no egress, no published ports", "emulators execute nothing", "synthetic data only"],
        "icon": "mask",
    },
    {
        "key": "cerberus-warden", "name": "Cerberus Warden", "repo": "harshagv/cerberus-warden",
        "site": "https://cerberus-warden.harshagv.me",
        "tagline": "Three heads, one gate.",
        "pitch": "A model-agnostic, three-team multi-agent system that turns a coding agent into an authorization-first security-validation platform.",
        "domain": "AUTHORIZED SECURITY VALIDATION · ANY LLM",
        "status": "V1 SHIPPED",
        "agents": ["Signed scope", "Emulate", "Exploit", "Remediate", "Re-test"],
        "gate_title": "RE-TEST GATE", "gate": "exploit stops firing", "stamp": "FIX HOLDS",
        "guard": "kill switch",
        "facts": ["3 agent teams", "any LLM, or none", "6 emulator ranges", "MIT"],
        "rules": ["live targets need human approval", "signed scope or no run", "hash-chained audit"],
        "icon": "gate",
    },
    {
        "key": "cyber-incident-ledger", "name": "Cyber Incident Ledger", "repo": "harshagv/cyber-incident-ledger",
        "site": "https://cyber-incident-ledger.harshagv.me",
        "kind": "OPEN DATA",
        "tagline": "Every major cyber incident. Sourced.",
        "pitch": "An open, sourced record of major cybersecurity incidents, from the Morris Worm to this week's advisories. It updates itself from official feeds.",
        "domain": "DATA CC BY 4.0 · CODE MIT",
        "status": "LIVE",
        "agents": ["Collect", "Enrich", "Dedupe", "Criteria", "Score", "Validate"],
        "gate_title": "EVIDENCE GATE", "gate": "Tier 1/2 source only", "stamp": "CONFIRMED",
        "guard": "news never confirms",
        "facts": ["1988 → today", "tiered sources", "self-updating", "open data"],
        "rules": ["news never confirms", "severity computed, not judged", "no leaked data, ever"],
        "icon": "book",
    },
    {
        "key": "lodgr", "name": "Lodgr", "repo": "harshagv/lodgr",
        "site": "https://lodgr.harshagv.me",
        "tagline": "Agents prepare. You sign.",
        "pitch": "Self-hosted agents for CA firms in India and CPA practices in Australia. A qualified human signs every draft.",
        "domain": "CA · INDIA  //  CPA · AUSTRALIA",
        "status": "IN BUILD",
        "agents": ["Health Check", "Intake", "Reconcile", "Returns Prep",
                   "Watchdog", "Notice Desk", "Audit Assist", "Practice Desk"],
        "gate": "CA / CPA signs", "guard": "four-eyes rule",
        "facts": ["8 agents", "10 connectors", "built by 3 agent teams"],
        "rules": ["four-eyes rule", "LLMs never decide a tax number", "unknown means unknown"],
        "icon": "ledger",
    },
]

ICON = {
    "shield": ["M12 2l8 3.2V11c0 5-3.4 9.3-8 11-4.6-1.7-8-6-8-11V5.2z", "M8.5 12l2.5 2.5 4.5-5"],
    "ledger": ["M5 3h11l3 3v15H5z", "M8.5 9h7M8.5 13h7M8.5 17h4"],
    "gate": ["M5 21V11a7 7 0 0 1 14 0v10", "M9 21v-5.5h6V21", "M8.5 8.5h.01M12 6.8h.01M15.5 8.5h.01"],
    "book": ["M4 5.5A2.5 2.5 0 0 1 6.5 3H19v15H6.5A2.5 2.5 0 0 0 4 20.5z", "M4 20.5A2.5 2.5 0 0 0 6.5 23H19v-5", "M8 7.5h7M8 11h5"],
    "mask": ["M4 4.5c5.3 1.6 10.7 1.6 16 0V12c0 5-3.6 8.5-8 8.5S4 17 4 12z", "M7.6 10.4c.9-.7 2-.7 2.9 0M13.5 10.4c.9-.7 2-.7 2.9 0", "M9 15.2c1.8 1.3 4.2 1.3 6 0"],
}


# ───────────────────────────── LIVE REPO DATA ─────────────────────────────
REPO_Q = """query($o: String!, $n: String!) {
  repository(owner: $o, name: $n) {
    stargazerCount pushedAt
    defaultBranchRef { target { ... on Commit {
      history(first: 1) { totalCount nodes { messageHeadline committedDate abbreviatedOid } }
    } } }
  }
}"""


def fetch_repo(token, full):
    owner, name = full.split("/")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": REPO_Q, "variables": {"o": owner, "n": name}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-project-cards"})
    with urllib.request.urlopen(req, timeout=20) as r:
        data = json.load(r)
    repo = (data.get("data") or {}).get("repository")
    if not repo:
        raise RuntimeError(f"no data for {full}: {data.get('errors')}")
    hist = repo["defaultBranchRef"]["target"]["history"]
    head = hist["nodes"][0] if hist["nodes"] else {}
    return {"commits": hist["totalCount"], "stars": repo["stargazerCount"],
            "headline": head.get("messageHeadline", ""), "sha": head.get("abbreviatedOid", ""),
            "date": head.get("committedDate", "")}


def sample_live():
    return {
        "patchwarden": {"commits": 312, "stars": 4, "sha": "e356880", "date": "2026-12-07T01:36:33Z",
                        "headline": "chore: remove bundled security-audit skill copy"},
        "artex-mirage": {"commits": 64, "stars": 0, "sha": "5760feb", "date": "2026-12-10T06:30:10Z",
                         "headline": "Merge site: ARTEX Mirage platform overview"},
        "cerberus-warden": {"commits": 41, "stars": 0, "sha": "9f29cbd", "date": "2026-12-18T12:08:25Z",
                            "headline": "Add GitHub Pages deploy workflow for the static site"},
        "cyber-incident-ledger": {"commits": 230, "stars": 1, "sha": "f5c2762", "date": "2026-12-17T22:01:32Z",
                                  "headline": "data: +3 new, 2 updated (sources ok 14/15)"},
        "lodgr": {"commits": 486, "stars": 2, "sha": "554e56c", "date": "2026-12-08T06:03:33Z",
                  "headline": "site: M5 marketing site (Astro) with status, trust and calendar generated from code and tests"},
    }


def _day(iso):
    try:
        return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).strftime("%b %d").lower()
    except Exception:
        return ""


def clip(s, n):
    return s if len(s) <= n else s[: max(n - 1, 1)].rstrip() + "…"


def live_line(p, lv, room):
    """(label, value, tail) for the activity strip, sized to `room` characters."""
    if not lv:
        return "repo", p["repo"], ""
    tail = f"{lv['commits']:,} commits" + (f" · ★ {lv['stars']}" if lv.get("stars") else "")
    head = f"{_day(lv['date'])} · {lv['sha']}  "
    msg = clip(lv["headline"], max(room - len("last commit ") - len(head) - len(tail) - 6, 12))
    return "last commit", head + msg, tail


# ───────────────────────────── shared pieces ─────────────────────────────
def tw(s, size, k=.6):
    return len(s) * size * k


def wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + [cur]


def svg_doc(W, H, title, desc, css, body, rx=18, extra_rm="", extra_defs=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d" font-family="{MONO}">
  <title id="t">{esc(title)}</title>
  <desc id="d">{esc(desc)}</desc>
  <defs>
    {defs_common()}
    {card_clip(W, H, rx)}{extra_defs}
    <style>{css_common(H)}{css}{reduced_motion(".tok, .stamp, .lit { display: none; } " + extra_rm)}
    </style>
  </defs>
  {frame(W, H, rx)}{body}
  {overlay(W, H, rx, beam=False)}
</svg>
"""


def icon_svg(name, x, y, scale=1.0, delay=.3):
    paths = "".join(f'<path class="draw" pathLength="100" style="animation-delay:{delay + k * .15:.2f}s" d="{d}"/>'
                    for k, d in enumerate(ICON[name]))
    return (f'<g transform="translate({x} {y}) scale({scale})" fill="none" stroke="{ACCENT}" stroke-width="1.7" '
            f'stroke-linecap="round" stroke-linejoin="round">{paths}</g>')


def status_chip(x, y, text, anchor="start"):
    w = tw(text, 11) + 1.3 * len(text) + 28        # include the letter spacing
    x0 = x if anchor == "start" else x - w
    return (f'<g><rect x="{x0:.1f}" y="{y - 14}" width="{w:.1f}" height="20" rx="10" fill="none" stroke="{ACCENT}" stroke-width="1.2"/>'
            f'<circle class="pulse" cx="{x0 + 11:.1f}" cy="{y - 4}" r="3" fill="{ACCENT}"/>'
            f'<text x="{x0 + 19:.1f}" y="{y}" font-size="11" font-weight="700" fill="{ACCENT}" letter-spacing="1.3">{esc(text)}</text></g>'), w


SHARED_CSS = """
      @keyframes draw { from { stroke-dashoffset: 100; } to { stroke-dashoffset: 0; } }
      .draw { stroke-dasharray: 100; animation: draw .9s cubic-bezier(.6,0,.2,1) both; }
      .tok, .lit, .stamp { opacity: 0; }
      .stamp { transform-box: fill-box; transform-origin: center; }"""


def token_css(name, pts, start, cycle, travel=.68):
    """Keyframes that walk a dot through pts (absolute coords) over `travel` of the cycle.
    Returns (css, arrival fractions per point)."""
    segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    total = sum(segs) or 1
    acc, fr = 0, [0.0]
    for s in segs:
        acc += s
        fr.append(acc / total * travel)
    frames = []
    for (x, y), f in zip(pts, fr):
        frames.append(f"{f * 100:.2f}% {{ transform: translate({x:.1f}px, {y:.1f}px); opacity: 1; }}")
    frames.append(f"{min(fr[-1] * 100 + 4, 99):.2f}% {{ transform: translate({pts[-1][0]:.1f}px, {pts[-1][1]:.1f}px); opacity: 0; }}")
    frames.append(f"100% {{ transform: translate({pts[-1][0]:.1f}px, {pts[-1][1]:.1f}px); opacity: 0; }}")
    css = (f"\n      @keyframes {name} {{ {' '.join(frames)} }}"
           f"\n      .{name} {{ animation: {name} {cycle}s linear {start}s infinite; }}")
    return css, fr


LIT_KF = """
      @keyframes unstamp { 0% { opacity: 1; } 3% { opacity: 0; } 30% { opacity: 0; } 36%, 100% { opacity: 1; } }
      @keyframes lit { 0% { opacity: 1; } 14% { opacity: 0; } 100% { opacity: 0; } }
      @keyframes stamp { 0% { opacity: 0; transform: scale(.5); } 4% { opacity: 1; transform: scale(1.15); }
                         7% { transform: scale(1); } 26% { opacity: 1; } 34%, 100% { opacity: 0; transform: scale(1); } }"""


# ───────────────────────────── A · MISSION CARD ─────────────────────────────
def card_a(p, lv, idx):
    W = 1000
    cycle, start = 7.0, 1.4
    css = [SHARED_CSS, LIT_KF]
    b = []
    # left column
    chip, chip_w = status_chip(32, 46, p["status"])
    b.append(f'\n  <g class="fade" style="animation-delay:.1s">{chip}'
             f'<text x="{32 + chip_w + 12:.1f}" y="46" font-size="11" fill="{MUTED}" letter-spacing="1.5">0{idx + 1} / {esc(p.get("kind", "AGENTIC AI"))}</text></g>')
    b.append(f'\n  <g class="fade" style="animation-delay:.2s">{icon_svg(p["icon"], 32, 66, 1.45)}'
             f'<text x="78" y="96" font-family="{SANS}" font-size="38" font-weight="750" fill="{TEXT}" letter-spacing="-1">{esc(p["name"])}</text></g>')
    tl = wrap(p["tagline"], 44)
    b.append("".join(f'\n  <text class="fade" style="animation-delay:{.35 + i * .1:.2f}s" x="32" y="{132 + i * 26}" font-family="{SANS}" '
                     f'font-size="21" font-weight="700" fill="{ACCENT}" letter-spacing="-.4">{esc(t)}</text>' for i, t in enumerate(tl)))
    py = 132 + 26 * (len(tl) - 1) + 30
    pl = wrap(p["pitch"], 54)[:3]
    b.append("".join(f'\n  <text class="fade" style="animation-delay:.55s" x="32" y="{py + i * 20}" font-family="{SANS}" '
                     f'font-size="14.5" fill="{SUBTLE}">{esc(t)}</text>' for i, t in enumerate(pl)))
    fy, fx = py + 20 * len(pl) + 14, 32
    H = max(int(fy + 24 + 62), 324)   # same height for every card when the copy allows
    for k, f in enumerate(p["facts"]):
        w = tw(f, 11.5) + 20
        b.append(f'\n  <g class="fade" style="animation-delay:{.7 + k * .08:.2f}s"><rect x="{fx:.1f}" y="{fy}" width="{w:.1f}" height="24" rx="6" '
                 f'fill="{PANEL}" stroke="{BORDER}"/><text x="{fx + 10:.1f}" y="{fy + 16}" font-size="11.5" fill="{TEXT}">{esc(f)}</text></g>')
        fx += w + 8

    # right column: agent pipeline (boustrophedon rows) → human sign-off gate
    ax0, ax1 = 500, W - 32
    b.append(f'\n  <text class="fade" style="animation-delay:.2s" x="{ax1}" y="46" font-size="11" fill="{MUTED}" text-anchor="end" letter-spacing="1.3">{esc(p["domain"])}</text>')
    rows_n = 1 if len(p["agents"]) <= 3 else 2
    per = math.ceil(len(p["agents"]) / rows_n)
    rows = [p["agents"][i:i + per] for i in range(0, len(p["agents"]), per)]
    ph, gap = 30, 12
    centers, pills = [], []
    for r, row in enumerate(rows):
        ws = [tw(a, 11.5, .6) + 26 for a in row]
        span = sum(ws) + gap * (len(ws) - 1)
        x = ax0 + (ax1 - ax0 - span) / 2
        y = 74 + r * 50
        pos = []
        for a, w in zip(row, ws):
            pos.append((a, x, w))
            x += w + gap
        if r % 2:
            pos = pos[::-1]
        for a, x, w in pos:
            centers.append((x + w / 2, y + ph / 2))
            pills.append((a, x, y, w))
    gy = 74 + rows_n * 50 + 6
    gate_c = (ax0 + 10 + 28, gy + 20)
    pts = centers + [gate_c]
    tcss, fr = token_css(f"tokA{idx}", pts, start, cycle)
    css.append(tcss)
    line = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    b.append(f'\n  <path class="fade" style="animation-delay:.6s" d="{line}" fill="none" stroke="{ACCENT}" stroke-opacity=".35" stroke-width="1.5" stroke-dasharray="3 5"/>')
    for k, (a, x, y, w) in enumerate(pills):
        b.append(f'\n  <g class="fade" style="animation-delay:{.5 + k * .06:.2f}s">'
                 f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{ph}" rx="15" fill="{PANEL}" stroke="{BORDER}" stroke-width="1.2"/>'
                 f'<rect class="lit" style="animation:lit {cycle}s ease-out {start + fr[k] * cycle:.2f}s infinite" x="{x:.1f}" y="{y}" width="{w:.1f}" height="{ph}" rx="15" fill="{ACCENT}" fill-opacity=".16" stroke="{ACCENT}" stroke-width="1.4"/>'
                 f'<text x="{x + w / 2:.1f}" y="{y + 19.5}" font-size="11.5" fill="{TEXT}" text-anchor="middle">{esc(a)}</text></g>')
    gx0, gx1 = ax0 + 10, ax1 - 10
    rules = list(p.get("rules", []))
    while rules and tw("↳ " + " · ".join(rules), 10.5, .63) > gx1 - gx0:   # drop rules until the line fits
        rules.pop()
    rules_txt = " · ".join(rules)
    gate_title, stamp = p.get("gate_title", "HUMAN SIGN-OFF"), p.get("stamp", "APPROVED")
    stamp_w = tw("✓ " + stamp, 11) + 1.3 * (len(stamp) + 2) + 22
    gate_end = gx0 + 44 + tw(gate_title, 12) + 1.6 * len(gate_title) + 8 + tw(p["gate"], 12)
    if gate_end > gx1 - stamp_w - 16:
        print(f"warning: {p['key']} gate text overlaps its stamp; shorten 'gate'")
    b.append(f"""
  <g class="fade" style="animation-delay:.9s">
    <rect x="{gx0}" y="{gy}" width="{gx1 - gx0}" height="40" rx="10" fill="{ACCENT}" fill-opacity=".07" stroke="{ACCENT}" stroke-width="1.4" stroke-dasharray="5 4"/>
    {icon_svg("shield", gx0 + 14, gy + 9, .92, 1.0)}
    <text x="{gx0 + 44}" y="{gy + 25}" font-size="12" font-weight="700" fill="{ACCENT}" letter-spacing="1.6">{esc(gate_title)}</text>
    <text x="{gx0 + 44 + tw(gate_title, 12) + 1.6 * len(gate_title) + 8:.1f}" y="{gy + 25}" font-size="12" fill="{SUBTLE}">{esc(p["gate"])}</text>
  </g>
  <text class="fade" style="animation-delay:1s" x="{gx0 + 4}" y="{gy + 62}" font-size="10.5" fill="{MUTED}" letter-spacing=".3">↳ {esc(rules_txt)}</text>
  <g class="stamp" style="animation:stamp {cycle}s ease-out {start + fr[-1] * cycle:.2f}s infinite">
    <rect x="{gx1 - 12 - stamp_w:.1f}" y="{gy + 8}" width="{stamp_w:.1f}" height="24" rx="12" fill="{ACCENT}"/>
    <text x="{gx1 - 12 - stamp_w / 2:.1f}" y="{gy + 24.5}" font-size="11" font-weight="700" fill="{BG}" text-anchor="middle" letter-spacing="1.3">✓ {esc(stamp)}</text>
  </g>
  <circle class="tok tokA{idx}" r="5.5" fill="{TEXT}" filter="url(#glow)"/>""")

    # live strip
    sy = H - 42
    host = p["site"].replace("https://", "") + " ↗"
    label, val, tail = live_line(p, lv, int((W - 64) / (12 * .6)) - len(host) - 8)
    b.append(f"""
  <g class="fade" style="animation-delay:1.1s">
    <path d="M24 {sy - 10}H{W - 24}" stroke="{BORDER}"/>
    <text x="32" y="{sy + 14}" font-size="12" xml:space="preserve"><tspan fill="{ACCENT}">● </tspan><tspan fill="{MUTED}">{esc(label)} </tspan><tspan fill="{TEXT}">{esc(val)}</tspan>{f'<tspan fill="{MUTED}">  │  {esc(tail)}</tspan>' if tail else ''}</text>
    <text x="{W - 32}" y="{sy + 14}" font-size="12" fill="{ACCENT}" text-anchor="end">{esc(host)}</text>
  </g>""")
    desc = (f"{p['name']}: {p['tagline']} {p['pitch']} Pipeline: {', '.join(p['agents'])}; then "
            f"{p.get('gate_title', 'human sign-off').lower()} ({p['gate']}, {p['guard']}). Status: {p['status'].lower()}.")
    return svg_doc(W, H, p["name"], desc, "".join(css), "".join(b))


# ───────────────────────────── B · DOSSIER ROW ─────────────────────────────
def card_b(p, lv, idx):
    W, H = 1000, 138
    cycle, start = 6.0, 1.2
    css = [SHARED_CSS, LIT_KF, f"""
      @keyframes barIn {{ from {{ transform: scaleY(0); }} to {{ transform: scaleY(1); }} }}
      .bar {{ transform-box: fill-box; transform-origin: 50% 0; animation: barIn .6s cubic-bezier(.2,.7,.2,1) .1s both; }}"""]
    b = [f'\n  <rect class="bar" x="0" y="0" width="4" height="{H}" fill="{ACCENT}" clip-path="url(#card)"/>']
    b.append(f"""
  <g class="fade" style="animation-delay:.1s">
    <text x="28" y="{H / 2 + 5}" font-size="15" font-weight="700" fill="{ACCENT}">0{idx + 1}</text>
    <circle cx="88" cy="{H / 2}" r="24" fill="{PANEL}" stroke="{BORDER}" stroke-width="1.5"/>
    {icon_svg(p["icon"], 76, H / 2 - 12, 1.0)}
  </g>""")
    nx = 132
    chip, _ = status_chip(nx + tw(p["name"], 22, .56) + 16, 40, p["status"])
    b.append(f"""
  <g class="fade" style="animation-delay:.2s">
    <text x="{nx}" y="41" font-family="{SANS}" font-size="22" font-weight="750" fill="{TEXT}" letter-spacing="-.5">{esc(p["name"])}</text>
    {chip}
    <text x="{nx}" y="64" font-family="{SANS}" font-size="15" font-weight="650" fill="{ACCENT}">{esc(p["tagline"])}</text>
  </g>
  <text class="fade" style="animation-delay:.2s" x="{W - 28}" y="40" font-size="13" fill="{ACCENT}" text-anchor="end">site ↗</text>""")
    # agent chips → sign-off chip
    y, h = 78, 24
    gate = f"✓ {p['gate']}"
    for fs in (10.5, 10, 9.5, 9):                    # fit agents + arrow + sign-off chip in the row
        pad, gp = (18, 6) if fs >= 10 else (14, 5)
        need = sum(tw(a, fs) + pad for a in p["agents"]) + gp * len(p["agents"]) + 22 + tw(gate, fs) + 22
        if nx + need <= W - 24:
            break
    x, chips = nx, []
    for a in p["agents"]:
        w = tw(a, fs) + pad
        chips.append((a, x, w))
        x += w + gp
    arrow_x = x + 2
    gw = tw(gate, fs) + 22
    gx = arrow_x + 20
    pts = [(cx + w / 2, y + h / 2) for _, cx, w in chips] + [(gx + gw / 2, y + h / 2)]
    tcss, fr = token_css(f"tokB{idx}", pts, start, cycle)
    css.append(tcss)
    for k, (a, cx, w) in enumerate(chips):
        b.append(f'\n  <g class="fade" style="animation-delay:{.4 + k * .05:.2f}s">'
                 f'<rect x="{cx:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="6" fill="{PANEL}" stroke="{BORDER}"/>'
                 f'<rect class="lit" style="animation:lit {cycle}s ease-out {start + fr[k] * cycle:.2f}s infinite" x="{cx:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="6" fill="{ACCENT}" fill-opacity=".16" stroke="{ACCENT}"/>'
                 f'<text x="{cx + pad / 2:.1f}" y="{y + 16}" font-size="{fs}" fill="{TEXT}">{esc(a)}</text></g>')
    b.append(f"""
  <g class="fade" style="animation-delay:.9s">
    <text x="{arrow_x + 3:.1f}" y="{y + 16}" font-size="12" fill="{MUTED}">→</text>
    <rect x="{gx:.1f}" y="{y}" width="{gw:.1f}" height="{h}" rx="12" fill="{ACCENT}" fill-opacity=".08" stroke="{ACCENT}" stroke-dasharray="4 3"/>
    <text style="animation:unstamp {cycle}s ease-out {start + fr[-1] * cycle:.2f}s infinite" x="{gx + 11:.1f}" y="{y + 16}" font-size="{fs}" font-weight="700" fill="{ACCENT}">{esc(gate)}</text>
  </g>
  <g class="stamp" style="animation:stamp {cycle}s ease-out {start + fr[-1] * cycle:.2f}s infinite">
    <rect x="{gx:.1f}" y="{y}" width="{gw:.1f}" height="{h}" rx="12" fill="{ACCENT}"/>
    <text x="{gx + gw / 2:.1f}" y="{y + 16}" font-size="{fs}" font-weight="700" fill="{BG}" text-anchor="middle">✓ {esc(p.get("stamp", "APPROVED"))}</text>
  </g>""")
    label, val, tail = live_line(p, lv, 118)
    b.append(f'\n  <text class="fade" style="animation-delay:1s" x="{nx}" y="{H - 16}" font-size="11.5" xml:space="preserve">'
             f'<tspan fill="{ACCENT}">● </tspan><tspan fill="{MUTED}">{esc(label)} </tspan><tspan fill="{SUBTLE}">{esc(val)}</tspan>'
             + (f'<tspan fill="{MUTED}">  │  {esc(tail)}</tspan>' if tail else "") + '</text>')
    desc = f"{p['name']}: {p['tagline']} Pipeline: {', '.join(p['agents'])}, then {p.get('gate_title', 'human sign-off').lower()} ({p['gate']}). Status: {p['status'].lower()}."
    return svg_doc(W, H, p["name"], desc, "".join(css), "".join(b), rx=14)


# ───────────────────────────── C · CONTROL PLANE ─────────────────────────────
def card_c(projects, live):
    W = 1000
    lane_h, top = 128, 74
    H = top + lane_h * len(projects) + 22 + 24 * len(projects) + 18
    cycle = 8.0
    css = [SHARED_CSS, LIT_KF]
    b = []
    b.append(f"""
  <text x="28" y="42" font-size="15" xml:space="preserve"><tspan fill="{ACCENT}">$ </tspan><tspan fill="{TEXT}">ls ~/agents --supervised</tspan></text>
  <text x="{W - 28}" y="42" font-size="12" fill="{MUTED}" text-anchor="end" letter-spacing="1">{len(projects)} systems · <tspan fill="{ACCENT}">1 rule: no agent approves its own work</tspan></text>""")
    gcx = W - 118
    gcy = top + lane_h * len(projects) / 2 - 6
    lx0, lx1 = 262, gcx - 120
    for li, p in enumerate(projects):
        cy = top + li * lane_h + lane_h / 2 - 6
        start = 1.4 + li * cycle / 2
        tl = wrap(p["tagline"], 26)[:2]
        chip, _ = status_chip(28, cy + 4 + 17 * len(tl) + 16, p["status"])
        b.append(f"""
  <g class="fade" style="animation-delay:{.15 + li * .15:.2f}s">
    {icon_svg(p["icon"], 28, cy - 37, 1.05)}
    <text x="60" y="{cy - 18}" font-family="{SANS}" font-size="22" font-weight="750" fill="{TEXT}" letter-spacing="-.5">{esc(p["name"])}</text>
    {"".join(f'<text x="28" y="{cy + 4 + i * 17}" font-family="{SANS}" font-size="13.5" font-weight="650" fill="{ACCENT}">{esc(t)}</text>' for i, t in enumerate(tl))}
    {chip}
  </g>""")
        n = len(p["agents"])
        step = (lx1 - lx0) / (n - 1) if n > 1 else 0
        nodes = [(lx0 + i * step, cy) for i in range(n)]
        # lane line + curve into the gate
        c1 = (lx1 + 60, cy)
        b.append(f'\n  <path class="fade" style="animation-delay:.5s" d="M{lx0 - 14} {cy}H{lx1}C{c1[0]} {c1[1]} {gcx - 110} {gcy} {gcx - 52} {gcy}" '
                 f'fill="none" stroke="{ACCENT}" stroke-opacity=".35" stroke-width="1.5" stroke-dasharray="3 5"/>')
        pts = nodes + [(lx1 + 42, cy + (gcy - cy) * .25), (gcx - 90, cy + (gcy - cy) * .85), (gcx - 52, gcy)]
        tcss, fr = token_css(f"tokC{li}", pts, start, cycle, travel=.62)
        css.append(tcss)
        for k, (a, (x, y)) in enumerate(zip(p["agents"], nodes)):
            above = k % 2 == 0
            ty = y - 16 if above else y + 26
            b.append(f'\n  <g class="fade" style="animation-delay:{.45 + li * .15 + k * .05:.2f}s">'
                     f'<circle cx="{x:.1f}" cy="{y}" r="6.5" fill="{PANEL}" stroke="{ACCENT}" stroke-width="1.5"/>'
                     f'<circle class="lit" style="animation:lit {cycle}s ease-out {start + fr[k] * cycle:.2f}s infinite" cx="{x:.1f}" cy="{y}" r="6.5" fill="{ACCENT}"/>'
                     f'<text x="{x:.1f}" y="{ty}" font-size="11" fill="{SUBTLE}" text-anchor="middle">{esc(a)}</text></g>')
        b.append(f'\n  <circle class="tok tokC{li}" r="5" fill="{TEXT}" filter="url(#glow)"/>')
        # stamp at the gate on this lane's arrival
        b.append(f'\n  <g class="stamp" style="animation:stamp {cycle}s ease-out {start + fr[-1] * cycle:.2f}s infinite">'
                 f'<rect x="{gcx - 58}" y="{gcy + 64}" width="116" height="24" rx="12" fill="{ACCENT}"/>'
                 f'<text x="{gcx}" y="{gcy + 80.5}" font-size="10.5" font-weight="700" fill="{BG}" text-anchor="middle" letter-spacing="1">✓ {esc(p["name"].upper())}</text></g>')
    # the gate
    b.append(f"""
  <g class="fade" style="animation-delay:.8s">
    <circle cx="{gcx}" cy="{gcy}" r="70" fill="url(#halo)"/>
    <circle cx="{gcx}" cy="{gcy}" r="50" fill="none" stroke="{ACCENT}" stroke-opacity=".25" stroke-dasharray="4 6" class="spin" style="transform-origin:{gcx}px {gcy}px"/>
    <circle cx="{gcx}" cy="{gcy}" r="38" fill="{PANEL}" stroke="{ACCENT}" stroke-width="2"/>
    {icon_svg("shield", gcx - 17, gcy - 18, 1.45, 1.0)}
    <text x="{gcx}" y="{gcy + 58}" font-size="11.5" font-weight="700" fill="{ACCENT}" text-anchor="middle" letter-spacing="1.8">SIGN-OFF</text>
  </g>""")
    css.append("\n      .spin { animation: spin 24s linear infinite; }")
    # live lines
    ly = top + lane_h * len(projects) + 16
    b.append(f'\n  <path d="M24 {ly - 6}H{W - 24}" stroke="{BORDER}"/>')
    for li, p in enumerate(projects):
        label, val, tail = live_line(p, live.get(p["key"]), 104)
        b.append(f'\n  <text class="fade" style="animation-delay:{1.1 + li * .1:.2f}s" x="28" y="{ly + 20 + li * 24}" font-size="11.5" xml:space="preserve">'
                 f'<tspan fill="{ACCENT}">● </tspan><tspan fill="{TEXT}">{esc(p["key"])}</tspan><tspan fill="{MUTED}">  {esc(label)} </tspan>'
                 f'<tspan fill="{SUBTLE}">{esc(val)}</tspan>' + (f'<tspan fill="{MUTED}">  │  {esc(tail)}</tspan>' if tail else "") + '</text>')
    desc = (f"{len(projects)} agent systems as lanes merging into one sign-off gate: no agent approves its own work. "
            + " ".join(f"{p['name']} ({p['tagline']}): {', '.join(p['agents'])}." for p in projects))
    return svg_doc(W, H, "Agentic AI projects", desc, "".join(css), "".join(b))


# ───────────────────────────── build ─────────────────────────────
def build_all(out_dir, token=None, sample=False):
    """Write every design for every project (+ light twins). Never raises on the network."""
    live = {}
    if sample:
        live = sample_live()
    elif token:
        for p in PROJECTS:
            try:
                live[p["key"]] = fetch_repo(token, p["repo"])
            except Exception as e:
                print(f"{p['repo']}: live data unavailable ({e})")
    for i, p in enumerate(PROJECTS):
        save_pair(os.path.join(out_dir, f"project-a-{p['key']}.svg"), card_a(p, live.get(p["key"]), i))
        save_pair(os.path.join(out_dir, f"project-b-{p['key']}.svg"), card_b(p, live.get(p["key"]), i))
    save_pair(os.path.join(out_dir, "projects-c.svg"), card_c(PROJECTS, live))
    with open(os.path.join(out_dir, "projects.json"), "w", encoding="utf-8") as f:
        json.dump(live, f, indent=2)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="dist")
    ap.add_argument("--sample", action="store_true", help="sample live data (no network)")
    a = ap.parse_args()
    build_all(a.out_dir, os.environ.get("GITHUB_TOKEN"), a.sample)
