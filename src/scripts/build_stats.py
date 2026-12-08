#!/usr/bin/env python3
"""Render a phosphor-themed, animated GitHub stats card from the GraphQL API.

    GITHUB_TOKEN=... python src/scripts/build_stats.py --user harshagv --out-dir dist
    python src/scripts/build_stats.py --sample --out-dir /tmp/prev    # offline preview

Writes stats.svg + heatmap.svg, each with a -light.svg twin for GitHub's light theme.

Runs inside the profile-assets workflow. Self-hosting this card replaces the
third-party stats services, which are often rate-limited or down, and keeps the
palette consistent with the rest of the README. Pure stdlib.

Env:
  GITHUB_TOKEN    required (the workflow's token is enough for public data;
                  a PAT with read:user adds private contribution counts)
  EXCLUDE_LANGS   optional, comma-separated, e.g. "HTML,Jupyter Notebook"
"""
import argparse
import datetime as dt
import json
import os
import random
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from theme import (ACCENT, BORDER, DIM, MONO, MUTED, PANEL, TEXT,  # noqa: E402
                   card_clip, css_common, defs_common, esc, frame, overlay,
                   reduced_motion, save_pair)

QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    followers { totalCount }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalPullRequestReviewContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    recent: repositories(first: 5, ownerAffiliations: OWNER, privacy: PUBLIC,
                         orderBy: {field: PUSHED_AT, direction: DESC}) {
      nodes { nameWithOwner pushedAt }
    }
    repositories(first: 100, after: $cursor, ownerAffiliations: OWNER, isFork: false,
                 privacy: PUBLIC, orderBy: {field: STARGAZERS, direction: DESC}) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}"""


def gql(token, variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-stats-card"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(f"GraphQL error: {data['errors']}")
    return data["data"]["user"]


def fetch(login, token):
    cursor, repos, user = None, [], None
    while True:
        u = gql(token, {"login": login, "cursor": cursor})
        user = user or u
        repos += u["repositories"]["nodes"]
        page = u["repositories"]["pageInfo"]
        if not page["hasNextPage"]:
            break
        cursor = page["endCursor"]
    cc = user["contributionsCollection"]
    days = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    langs = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    profile_repo = f"{login}/{login}".lower()
    recent = [r for r in user["recent"]["nodes"] if r["nameWithOwner"].lower() != profile_repo]
    return {
        "last_push": recent[0] if recent else None,
        "contributions": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "reviews": cc["totalPullRequestReviewContributions"],
        "issues": cc["totalIssueContributions"],
        "repos": user["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos),
        "days": [(d["date"], d["contributionCount"]) for d in days],
        "langs": langs,
    }


def sample():
    rnd = random.Random(7)
    today = dt.date.today()
    days = [((today - dt.timedelta(days=i)).isoformat(),
             max(0, int(rnd.gauss(2.2, 2.6)))) for i in range(364, -1, -1)]
    return {"last_push": {"nameWithOwner": "harshagv/cloud-sec-labs", "pushedAt": f"{today.isoformat()}T09:14:00Z"},
            "contributions": sum(c for _, c in days), "commits": 512, "prs": 48, "reviews": 37,
            "issues": 19, "repos": 31, "stars": 74, "days": days,
            "langs": {"Python": 410_000, "HCL": 220_000, "Go": 160_000, "Shell": 90_000,
                      "TypeScript": 70_000, "Dockerfile": 20_000}}


def streaks(days):
    counts = [c for _, c in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    cur, i = 0, len(counts) - 1
    if i >= 0 and counts[i] == 0:      # today not yet contributed: don't break the streak
        i -= 1
    while i >= 0 and counts[i]:
        cur += 1
        i -= 1
    return cur, longest


def fmt(n):
    return f"{n / 1000:.1f}k" if n >= 10_000 else f"{n:,}"


def odometer(uid, x, y, value, size, fill, delay, glow=False):
    """Digits roll up like an odometer. Each digit is a 0-9-0-9 column that slides
    into place; the resting position is the real value, so with reduced motion
    (animation: none) the final number is what shows."""
    cw, lh = size * .6, size * 1.2
    cols, clip_w = [], cw * len(value) + 4
    for i, ch in enumerate(value):
        cx = x + i * cw
        if not ch.isdigit():
            cols.append(f'<text x="{cx:.1f}" y="{y}">{esc(ch)}</text>')
            continue
        d = int(ch)
        stop = 10 + d
        first_y = y - stop * lh
        spans = "".join(f'<tspan x="{cx:.1f}" dy="{0 if k == 0 else lh:.1f}">{k % 10}</tspan>' for k in range(20))
        dur = 1.1 + .25 * (len(value) - i)          # rightmost digits spin longest
        cols.append(f'<text class="roll" style="--f:{stop * lh:.1f}px;animation-duration:{dur:.2f}s;animation-delay:{delay:.2f}s" '
                    f'x="{cx:.1f}" y="{first_y:.1f}">{spans}</text>')
    return f"""
    <clipPath id="odo{uid}"><rect x="{x - 2}" y="{y - size * .88:.1f}" width="{clip_w:.1f}" height="{size * 1.06:.1f}"/></clipPath>
    <g clip-path="url(#odo{uid})" font-size="{size}" font-weight="700" fill="{fill}"{' filter="url(#glow)"' if glow else ''}>{"".join(cols)}</g>"""


def render(s, login):
    W, H = 1000, 424
    pad = 28
    cur, longest = streaks(s["days"])
    css = [css_common(H), """
      @keyframes grow { from { transform: scaleX(0); } to { transform: scaleX(1); } }
      .bar { transform-box: fill-box; transform-origin: 0 50%; animation: grow 1.1s cubic-bezier(.2,.7,.2,1) both; }
      @keyframes draw { from { stroke-dashoffset: 1000; } to { stroke-dashoffset: 0; } }
      .spark { stroke-dasharray: 1000; animation: draw 2.4s cubic-bezier(.4,0,.2,1) .6s both; }
      @keyframes rise { from { opacity: 0; transform: translateY(14px); } to { opacity: .9; transform: none; } }
      .area { opacity: 0; animation: rise 1.2s ease-out 1.2s forwards; }
      @keyframes roll { from { transform: translateY(var(--f)); } to { transform: none; } }
      .roll { animation: roll 1.6s cubic-bezier(.15,.85,.25,1) both; }"""]
    parts = []

    # ── header ──
    updated = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    parts.append(f"""
  <text x="{pad}" y="44" font-size="15" xml:space="preserve"><tspan fill="{ACCENT}">$ </tspan><tspan fill="{TEXT}">gh stats {esc(login)} --last 12mo</tspan></text>
  <text x="{W - pad}" y="44" font-size="12" fill="{MUTED}" text-anchor="end" letter-spacing="1">updated {updated}</text>""")

    # ── metrics grid (3 × 3) ──
    metrics = [
        ("contributions", s["contributions"], ACCENT), ("commits", s["commits"], TEXT), ("pull requests", s["prs"], TEXT),
        ("code reviews", s["reviews"], TEXT), ("issues", s["issues"], TEXT), ("public repos", s["repos"], TEXT),
        ("stars earned", s["stars"], TEXT), ("current streak", f"{cur}d", ACCENT), ("longest streak", f"{longest}d", TEXT),
    ]
    gx, gy, cw, rh = pad, 76, 168, 64
    parts.append(f'\n  <rect x="{pad - 8}" y="{gy - 10}" width="{3 * cw + 4}" height="{3 * rh + 10}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>')
    for i, (label, val, col) in enumerate(metrics):
        c, r = i % 3, i // 3
        x, y = gx + 14 + c * cw, gy + r * rh
        v = fmt(val) if isinstance(val, int) else val
        parts.append(f"""
  <g class="fade" style="animation-delay:{.15 + i * .07:.2f}s">
    {odometer(i, x, y + 30, v, 27, col, .3 + i * .08, col == ACCENT)}
    <text x="{x}" y="{y + 50}" font-size="12" fill="{MUTED}" letter-spacing="1.2">{esc(label)}</text>
  </g>""")

    # ── languages ──
    excl = {x.strip().lower() for x in os.environ.get("EXCLUDE_LANGS", "").split(",") if x.strip()}
    langs = sorted(((k, v) for k, v in s["langs"].items() if k.lower() not in excl), key=lambda kv: -kv[1])
    total = sum(v for _, v in langs) or 1
    top = langs[:6]
    lx = pad + 3 * cw + 28
    lw = W - pad - lx
    parts.append(f'\n  <text class="fade" x="{lx}" y="{gy + 6}" font-size="12" fill="{ACCENT}" letter-spacing="2" font-weight="700">TOP LANGUAGES <tspan fill="{MUTED}" font-weight="400">· by bytes, owned repos</tspan></text>')
    bar_x, bar_w = lx + 128, lw - 128 - 58
    for i, (name, size) in enumerate(top):
        y = gy + 34 + i * 29
        pct = 100 * size / total
        w = max(3, bar_w * size / top[0][1])
        col = ACCENT
        parts.append(f"""
  <g class="fade" style="animation-delay:{.3 + i * .08:.2f}s">
    <text x="{lx}" y="{y + 10}" font-size="14" fill="{TEXT}">{esc(name[:14])}</text>
    <rect x="{bar_x:.0f}" y="{y}" width="{bar_w:.0f}" height="12" rx="3" fill="{DIM}" fill-opacity=".55"/>
    <rect class="bar" style="animation-delay:{.45 + i * .1:.2f}s" x="{bar_x:.0f}" y="{y}" width="{w:.1f}" height="12" rx="3" fill="{col}" fill-opacity="{1 - i * .12:.2f}"/>
    <text x="{W - pad}" y="{y + 10}" font-size="13" fill="{MUTED}" text-anchor="end">{pct:.1f}%</text>
  </g>""")
    if not top:
        parts.append(f'\n  <text x="{lx}" y="{gy + 44}" font-size="14" fill="{MUTED}">no public code yet</text>')

    # ── weekly sparkline ──
    days = s["days"][-364:]
    weeks = [sum(c for _, c in days[i:i + 7]) for i in range(0, len(days), 7)]
    sx, sy, sw, sh = pad, 322, W - 2 * pad, 68
    weeks = weeks or [0, 0]
    peak = max(weeks) or 1
    step = sw / max(len(weeks) - 1, 1)
    pts = [(sx + i * step, sy + sh - sh * v / peak) for i, v in enumerate(weeks)]
    line = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    area = line + f" L{sx + sw:.1f} {sy + sh} L{sx} {sy + sh} Z"
    pi = max(range(len(weeks)), key=lambda i: weeks[i]) if weeks else 0
    px, py = pts[pi] if pts else (sx, sy)
    parts.append(f"""
  <text class="fade" style="animation-delay:.5s" x="{pad}" y="{sy - 20}" font-size="12" fill="{ACCENT}" letter-spacing="2" font-weight="700">ACTIVITY <tspan fill="{MUTED}" font-weight="400">· contributions per week, last 52 weeks</tspan></text>
  <path d="M{sx} {sy + sh}H{sx + sw}" stroke="{BORDER}"/>
  <path class="area" d="{area}" fill="url(#areaFill)"/>
  <path class="spark" pathLength="1000" d="{line}" fill="none" stroke="{ACCENT}" stroke-width="2" stroke-linejoin="round" filter="url(#glow)"/>
  <g class="fade" style="animation-delay:2.6s">
    <circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="{ACCENT}"/>
    <circle class="pulse" cx="{px:.1f}" cy="{py:.1f}" r="9" fill="none" stroke="{ACCENT}"/>
    <text x="{min(px + 14, W - pad - 90):.1f}" y="{max(py - 8, sy - 2):.1f}" font-size="12" fill="{TEXT}">peak {weeks[pi] if weeks else 0}/wk</text>
  </g>""")

    desc = (f"GitHub stats for {login}, last 12 months: {s['contributions']} contributions, {s['commits']} commits, "
            f"{s['prs']} pull requests, {s['reviews']} reviews, {s['issues']} issues, {s['repos']} public repos, "
            f"{s['stars']} stars; current streak {cur} days, longest {longest} days. Top languages: "
            + ", ".join(f"{n} {100 * v / total:.0f}%" for n, v in top) + ".")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d" font-family="{MONO}">
  <title id="t">GitHub stats — {esc(login)}</title>
  <desc id="d">{esc(desc)}</desc>
  <defs>
    {defs_common()}
    {card_clip(W, H)}
    <linearGradient id="areaFill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{ACCENT}" stop-opacity=".22"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/>
    </linearGradient>
    <style>{"".join(css)}{reduced_motion(".area { opacity: .9; }")}
    </style>
  </defs>
  {frame(W, H)}{"".join(parts)}
  {overlay(W, H)}
</svg>
"""


def render_heatmap(s, login):
    """Contribution calendar in the card style: columns light up week by week,
    then a scan line sweeps across every few seconds."""
    W, pad = 1000, 28
    cell, gap = 14, 3
    step = cell + gap
    x0, y0 = pad + 36, 88
    days = s["days"][-371:]
    cols, col = [], []
    for date, count in days:
        wd = (dt.date.fromisoformat(date).weekday() + 1) % 7      # 0 = Sunday, like GitHub
        if wd == 0 and col:
            cols.append(col)
            col = []
        col.append((date, count, wd))
    if col:
        cols.append(col)
    cols = cols[-53:]
    nz = sorted(c for _, c, _ in (d for c in cols for d in c) if c)
    q = [nz[int(len(nz) * f)] for f in (.25, .5, .75)] if nz else [1, 2, 3]

    def level(c):
        return 0 if c == 0 else 1 + sum(c > t for t in q)

    ops = {1: .28, 2: .52, 3: .76, 4: 1}
    H = y0 + 7 * step + 74
    total = sum(c for _, c, _ in (d for c in cols for d in c))
    active = sum(1 for c in cols for _, n, _ in c if n)
    best = max((d for c in cols for d in c), key=lambda d: d[1], default=("", 0, 0))
    css = [css_common(H), f"""
      @keyframes sweepX {{ 0% {{ transform: translateX(0); opacity: 0; }} 8% {{ opacity: 1; }} 70% {{ opacity: 1; }}
                          78%, 100% {{ transform: translateX({len(cols) * step + 40}px); opacity: 0; }} }}
      .sweep {{ opacity: 0; animation: sweepX 8s linear 2s infinite; }}"""]
    out, months, last_m = [], [], None
    for ci, c in enumerate(cols):
        x = x0 + ci * step
        m = dt.date.fromisoformat(c[0][0]).strftime("%b")
        if m != last_m and c[0][0][8:10] <= "07" and ci < len(cols) - 2:
            months.append(f'<text x="{x}" y="{y0 - 10}">{m.lower()}</text>')
            last_m = m
        elif last_m is None:
            last_m = m
        rects = "".join(
            f'<rect x="{x}" y="{y0 + wd * step}" width="{cell}" height="{cell}" rx="3" '
            + (f'fill="{DIM}" fill-opacity=".7"' if level(n) == 0 else f'fill="{ACCENT}" fill-opacity="{ops[level(n)]}"')
            + '/>'
            for date, n, wd in c)
        out.append(f'<g class="fade" style="animation-delay:{.1 + ci * .022:.3f}s">{rects}</g>')
    # trace the longest streak through the cells, oldest → newest (most recent wins ties)
    flat = [(ci, wd, n) for ci, c in enumerate(cols) for _, n, wd in c]
    best_run, run = (0, 0), 0
    for i, (_, _, n) in enumerate(flat):
        run = run + 1 if n else 0
        if run and run >= best_run[1]:
            best_run = (i - run + 1, run)
    trace = ""
    run_cells = flat[best_run[0]: best_run[0] + best_run[1]] if best_run[1] >= 2 else []
    if run_cells:
        outl = "".join(
            f'<rect class="sk" style="animation-delay:{1.5 + k * min(.05, 1.4 / len(run_cells)):.2f}s" x="{x0 + ci * step - 1}" '
            f'y="{y0 + wd * step - 1}" width="{cell + 2}" height="{cell + 2}" rx="3.5" fill="none" stroke="{TEXT}" stroke-width="1.4"/>'
            for k, (ci, wd, _) in enumerate(run_cells))
        bx0, bx1 = x0 + run_cells[0][0] * step, x0 + run_cells[-1][0] * step + cell
        by = y0 + 7 * step + 4
        trace = f"""
  <g>{outl}
    <path class="trace" pathLength="100" d="M{bx0} {by}v5H{bx1}v-5" fill="none" stroke="{TEXT}" stroke-width="1.4" stroke-opacity=".8"/>
    <text class="fade" style="animation-delay:2.6s" x="{(bx0 + bx1) / 2:.1f}" y="{by + 19}" font-size="10.5" fill="{TEXT}" text-anchor="middle" letter-spacing="1">longest streak {best_run[1]}d</text>
  </g>"""
    css.append("""
      @keyframes drawT { from { stroke-dashoffset: 100; } to { stroke-dashoffset: 0; } }
      .trace { stroke-dasharray: 100; animation: drawT 1.2s cubic-bezier(.5,0,.3,1) 1.9s both; }
      @keyframes skOn { 0% { opacity: 0; } 40% { opacity: 1; } 100% { opacity: .75; } }
      .sk { opacity: 0; animation: skOn .9s ease-out both; }
      @keyframes today { 0%, 100% { opacity: .25; transform: scale(1); } 50% { opacity: 1; transform: scale(1.12); } }
      .today { transform-box: fill-box; transform-origin: center; animation: today 1.8s ease-in-out infinite; }""")
    tci, twd = len(cols) - 1, cols[-1][-1][2]
    today_mark = (f'<rect class="today" x="{x0 + tci * step - 3}" y="{y0 + twd * step - 3}" width="{cell + 6}" height="{cell + 6}" '
                  f'rx="5" fill="none" stroke="{ACCENT}" stroke-width="2"/>'
                  f'<text class="fade" style="animation-delay:1.6s" x="{x0 + tci * step + cell / 2:.1f}" y="{y0 + 7 * step + 23}" '
                  f'font-size="10" fill="{ACCENT}" text-anchor="middle" letter-spacing="1">today</text>')
    # mark the best day
    marks = ""
    for ci, c in enumerate(cols):
        for date, n, wd in c:
            if date == best[0] and n:
                marks += (f'<rect class="pulse" x="{x0 + ci * step - 2}" y="{y0 + wd * step - 2}" width="{cell + 4}" height="{cell + 4}" '
                          f'rx="4" fill="none" stroke="{TEXT}" stroke-width="1.5"/>')
    lx = W - pad - 5 * (cell + 4) - 70
    legend = "".join(
        f'<rect x="{lx + 40 + k * (cell + 4)}" y="{H - 40}" width="{cell}" height="{cell}" rx="3" '
        + (f'fill="{DIM}" fill-opacity=".7"/>' if k == 0 else f'fill="{ACCENT}" fill-opacity="{ops[k]}"/>')
        for k in range(5))
    best_txt = (f"best day {best[1]} on {dt.date.fromisoformat(best[0]).strftime('%b %d').lower()}"
                if best[1] else "no contributions yet")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d" font-family="{MONO}">
  <title id="t">Contribution heatmap — {esc(login)}</title>
  <desc id="d">{total} contributions in the last 12 months across {active} active days; {esc(best_txt)}.</desc>
  <defs>
    {defs_common()}
    {card_clip(W, H)}
    <linearGradient id="sweepFill" x1="0" x2="1"><stop stop-color="{ACCENT}" stop-opacity="0"/><stop offset=".5" stop-color="{ACCENT}" stop-opacity=".22"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></linearGradient>
    <style>{"".join(css)}{reduced_motion(".sweep { display: none; } .sk { opacity: .75; }")}
    </style>
  </defs>
  {frame(W, H)}
  <text x="{pad}" y="44" font-size="15" xml:space="preserve"><tspan fill="{ACCENT}">$ </tspan><tspan fill="{TEXT}">gh contributions {esc(login)} --heatmap</tspan></text>
  <text x="{W - pad}" y="44" font-size="13" fill="{MUTED}" text-anchor="end" letter-spacing="1"><tspan fill="{ACCENT}" font-weight="700">{total:,}</tspan> contributions · last 12 months</text>
  <g font-size="11" fill="{MUTED}" letter-spacing="1">{"".join(months)}
    <text x="{pad}" y="{y0 + 1 * step + 11}">mon</text><text x="{pad}" y="{y0 + 3 * step + 11}">wed</text><text x="{pad}" y="{y0 + 5 * step + 11}">fri</text>
  </g>
  {"".join(out)}
  {marks}
  {trace}
  {today_mark}
  <rect class="sweep" x="{x0 - 40}" y="{y0 - 4}" width="40" height="{7 * step + 4}" fill="url(#sweepFill)"/>
  <text class="fade" style="animation-delay:1.4s" x="{pad}" y="{H - 29}" font-size="12" fill="{MUTED}" letter-spacing="1">{active} active days · {esc(best_txt)}</text>
  <g class="fade" style="animation-delay:1.4s" font-size="11" fill="{MUTED}">
    <text x="{lx}" y="{H - 29}">less</text>{legend}<text x="{lx + 40 + 5 * (cell + 4) + 4}" y="{H - 29}">more</text>
  </g>
  {overlay(W, H, beam=False)}
</svg>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default=os.environ.get("GITHUB_REPOSITORY_OWNER", "harshagv"))
    ap.add_argument("--out-dir", default="dist")
    ap.add_argument("--sample", action="store_true", help="render with fake data (no network)")
    a = ap.parse_args()
    if a.sample:
        stats = sample()
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            raise SystemExit("GITHUB_TOKEN is not set")
        stats = fetch(a.user, token)
    save_pair(os.path.join(a.out_dir, "stats.svg"), render(stats, a.user))
    save_pair(os.path.join(a.out_dir, "heatmap.svg"), render_heatmap(stats, a.user))
    cur, longest = streaks(stats["days"])
    live = {
        "built_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "contributions": stats["contributions"],
        "streak_cur": cur, "streak_long": longest,
        "last_push_repo": (stats.get("last_push") or {}).get("nameWithOwner"),
        "last_push_at": (stats.get("last_push") or {}).get("pushedAt"),
    }
    with open(os.path.join(a.out_dir, "live.json"), "w", encoding="utf-8") as f:
        json.dump(live, f, indent=2)
    print(f"wrote {os.path.join(a.out_dir, 'live.json')}")
    # Agentic AI project cards (live repo activity). Runs here so the workflow file needn't change.
    try:
        import build_projects
        build_projects.build_all(a.out_dir, token=None if a.sample else os.environ.get("GITHUB_TOKEN"), sample=a.sample)
    except Exception as e:
        print(f"project cards not built ({e})")


if __name__ == "__main__":
    main()
