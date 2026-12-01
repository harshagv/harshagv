#!/usr/bin/env python3
"""Render a phosphor-themed, animated GitHub stats card from the GraphQL API.

    GITHUB_TOKEN=... python src/scripts/build_stats.py --user harshagv --out dist/stats.svg
    python src/scripts/build_stats.py --sample --out /tmp/stats.svg    # offline preview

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
from theme import (ACCENT, BORDER, CYAN, DIM, MONO, MUTED, PANEL, TEXT, VIOLET,  # noqa: E402
                   card_clip, css_common, defs_common, esc, frame, overlay,
                   reduced_motion)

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
    return {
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
    return {"contributions": sum(c for _, c in days), "commits": 512, "prs": 48, "reviews": 37,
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
      .area { opacity: 0; animation: rise 1.2s ease-out 1.2s forwards; }"""]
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
        ("stars earned", s["stars"], VIOLET), ("current streak", f"{cur}d", ACCENT), ("longest streak", f"{longest}d", TEXT),
    ]
    gx, gy, cw, rh = pad, 76, 168, 64
    parts.append(f'\n  <rect x="{pad - 8}" y="{gy - 10}" width="{3 * cw + 4}" height="{3 * rh + 10}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>')
    for i, (label, val, col) in enumerate(metrics):
        c, r = i % 3, i // 3
        x, y = gx + 14 + c * cw, gy + r * rh
        v = fmt(val) if isinstance(val, int) else val
        parts.append(f"""
  <g class="fade" style="animation-delay:{.15 + i * .07:.2f}s">
    <text x="{x}" y="{y + 30}" font-size="27" font-weight="700" fill="{col}"{' filter="url(#glow)"' if col == ACCENT else ''}>{esc(v)}</text>
    <text x="{x}" y="{y + 50}" font-size="12" fill="{MUTED}" letter-spacing="1.2">{esc(label)}</text>
  </g>""")

    # ── languages ──
    excl = {x.strip().lower() for x in os.environ.get("EXCLUDE_LANGS", "").split(",") if x.strip()}
    langs = sorted(((k, v) for k, v in s["langs"].items() if k.lower() not in excl), key=lambda kv: -kv[1])
    total = sum(v for _, v in langs) or 1
    top = langs[:6]
    lx = pad + 3 * cw + 28
    lw = W - pad - lx
    parts.append(f'\n  <text class="fade" x="{lx}" y="{gy + 6}" font-size="12" fill="{CYAN}" letter-spacing="2" font-weight="700">TOP LANGUAGES <tspan fill="{MUTED}" font-weight="400">· by bytes, owned repos</tspan></text>')
    bar_x, bar_w = lx + 128, lw - 128 - 58
    for i, (name, size) in enumerate(top):
        y = gy + 34 + i * 29
        pct = 100 * size / total
        w = max(3, bar_w * size / top[0][1])
        col = (ACCENT, CYAN, VIOLET)[i % 3]
        parts.append(f"""
  <g class="fade" style="animation-delay:{.3 + i * .08:.2f}s">
    <text x="{lx}" y="{y + 10}" font-size="14" fill="{TEXT}">{esc(name[:14])}</text>
    <rect x="{bar_x:.0f}" y="{y}" width="{bar_w:.0f}" height="12" rx="3" fill="{DIM}" fill-opacity=".55"/>
    <rect class="bar" style="animation-delay:{.45 + i * .1:.2f}s" x="{bar_x:.0f}" y="{y}" width="{w:.1f}" height="12" rx="3" fill="{col}"/>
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
  <text class="fade" style="animation-delay:.5s" x="{pad}" y="{sy - 20}" font-size="12" fill="{CYAN}" letter-spacing="2" font-weight="700">ACTIVITY <tspan fill="{MUTED}" font-weight="400">· contributions per week, last 52 weeks</tspan></text>
  <path d="M{sx} {sy + sh}H{sx + sw}" stroke="{BORDER}"/>
  <path class="area" d="{area}" fill="url(#areaFill)"/>
  <path class="spark" pathLength="1000" d="{line}" fill="none" stroke="url(#accentU)" stroke-width="2" stroke-linejoin="round" filter="url(#glow)"/>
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
    <linearGradient id="accentU" x1="{pad}" y1="0" x2="{W - pad}" y2="0" gradientUnits="userSpaceOnUse"><stop stop-color="{ACCENT}"/><stop offset=".48" stop-color="{CYAN}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
    <linearGradient id="areaFill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{CYAN}" stop-opacity=".22"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>
    </linearGradient>
    <style>{"".join(css)}{reduced_motion(".area { opacity: .9; }")}
    </style>
  </defs>
  {frame(W, H)}{"".join(parts)}
  {overlay(W, H)}
</svg>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default=os.environ.get("GITHUB_REPOSITORY_OWNER", "harshagv"))
    ap.add_argument("--out", default="dist/stats.svg")
    ap.add_argument("--sample", action="store_true", help="render with fake data (no network)")
    a = ap.parse_args()
    if a.sample:
        stats = sample()
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            raise SystemExit("GITHUB_TOKEN is not set")
        stats = fetch(a.user, token)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(render(stats, a.user))
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
