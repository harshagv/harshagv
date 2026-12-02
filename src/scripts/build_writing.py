#!/usr/bin/env python3
"""Latest Medium posts as animated row cards, plus the README block that links them.

    python src/scripts/build_writing.py --out-dir dist --readme README.md \
        --raw https://raw.githubusercontent.com/harshagv/harshagv/output
    python src/scripts/build_writing.py --sample --out-dir /tmp/prev --no-readme

Writes writing-1.svg … writing-N.svg (each with a -light twin) plus posts.json, then
builds the live hero (hero.svg) from live.json + posts.json, and rewrites the
README between <!-- WRITING:START --> and <!-- WRITING:END --> so every row links
to its post. Never fails the workflow: if the feed can't be read or is empty, a
single "read on Medium" card is written instead. Pure stdlib.
"""
import argparse
import datetime as dt
import email.utils
import json
import hashlib
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(__file__))
from theme import (ACCENT, BG, BORDER, MONO, MUTED, PANEL, SANS, TEXT, card_clip, css_common,  # noqa: E402
                   defs_common, esc, frame, overlay, reduced_motion, save_pair)

MEDIUM_USER = "harshagv"
PROFILE = f"https://medium.com/@{MEDIUM_USER}"
FEED = f"https://medium.com/feed/@{MEDIUM_USER}"
MAX_POSTS = 3
START, END = "<!-- WRITING:START -->", "<!-- WRITING:END -->"


def fetch_posts():
    req = urllib.request.Request(FEED, headers={
        "User-Agent": "Mozilla/5.0 (profile-readme; +https://github.com/harshagv)",
        "Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.5"})
    with urllib.request.urlopen(req, timeout=20) as r:
        root = ET.fromstring(r.read())
    posts = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or PROFILE).split("?")[0]
        when = item.findtext("pubDate")
        pub = email.utils.parsedate_to_datetime(when) if when else None
        date = pub.strftime("%b %d, %Y") if pub else ""
        tags = [c.text.strip() for c in item.findall("category") if c.text][:3]
        if title:
            posts.append({"title": title, "link": link, "date": date, "tags": tags,
                          "iso": pub.isoformat() if pub else ""})
    return posts[:MAX_POSTS]


def sample_posts():
    """Offline preview data. The first post is dated 'today' so the NEW badge shows."""
    now = dt.datetime.now(dt.timezone.utc)
    return [
        {"title": "The Privilege Escalation Play: A Practical Guide to SUID Exploits in DVWA",
         "link": PROFILE, "date": now.strftime("%b %d, %Y"), "iso": now.isoformat(),
         "tags": ["privilege-escalation", "dvwa", "linux"]},
        {"title": "Forging the Arsenal: Your Automated DVWA PenTest Lab using Kali VM",
         "link": PROFILE, "date": "Feb 02, 2026", "iso": "2026-02-02T10:00:00+00:00", "tags": ["kali-linux", "pentesting"]},
        {"title": "SSH & SCP Setup Between Host and VM (Ubuntu/Kali) Using VirtualBox",
         "link": PROFILE, "date": "Aug 05, 2025", "iso": "2025-08-05T10:00:00+00:00", "tags": ["ssh", "virtualbox"]},
    ]


# Topic icon per post, picked from title + tags (first match wins), drawn on a 24-unit grid.
TOPICS = [
    ("escalate", ("privilege", "escalation", "suid", "sudo", "root")),
    ("key", ("ssh", "scp", "key", "crypt", "pki", "tls", "certificate")),
    ("wheel", ("kubernetes", "k8s", "container", "docker", "helm")),
    ("cloud", ("aws", "azure", "cloud", "gcp", "serverless")),
    ("terminal", ("lab", "kali", "dvwa", "pentest", "linux", "vm", "terminal", "bash", "automat")),
    ("lock", ("zero trust", "zero-trust", "iam", "identity", "auth", "secret")),
]
ICONS = {
    "escalate": ["M4 20h5v-5h5v-5h5", "M14.5 4H20v5.5", "M20 4l-6.5 6.5"],
    "key": ["M12 15a4 4 0 1 1-8 0a4 4 0 1 1 8 0", "M10.8 12.2L19 4", "M15.5 7.5l2.2 2.2", "M18 5l2 2"],
    "wheel": ["M12 3a9 9 0 1 1 0 18a9 9 0 1 1 0-18", "M12 8.5a3.5 3.5 0 1 1 0 7a3.5 3.5 0 1 1 0-7", "M12 3v5.5M12 15.5V21M3 12h5.5M15.5 12H21"],
    "cloud": ["M6.5 19a4.5 4.5 0 0 1-.42-8.98A6 6 0 0 1 17.7 8.6 4.5 4.5 0 0 1 18 19H6.5z"],
    "terminal": ["M3 5h18v14H3z", "M7 10l3 2.2-3 2.2", "M12.5 15H17"],
    "lock": ["M6 11h12v9H6z", "M8.5 11V8a3.5 3.5 0 0 1 7 0v3", "M12 14.5v2.5"],
    "shield": ["M12 2l8 3.2V11c0 5-3.4 9.3-8 11-4.6-1.7-8-6-8-11V5.2z", "M8.5 12l2.5 2.5 4.5-5"],
    "medium": ["M4 6h16v12H4z", "M7 9.5l2.5 5 2.5-5 2.5 5 2.5-5"],
}


def topic(post):
    hay = (post["title"] + " " + " ".join(post.get("tags", []))).lower()
    for name, words in TOPICS:
        if any(w in hay for w in words):
            return name
    return "shield"


def wrap(text, width):
    """One line if it fits; otherwise two balanced lines (split at the space nearest
    the middle, so neither line is a one-word stub). The second line is clipped if needed."""
    if len(text) <= width:
        return [text]
    spaces = [i for i, ch in enumerate(text) if ch == " "]
    fits = [i for i in spaces if i <= width] or spaces[:1]
    cut = min(fits, key=lambda i: abs(i - len(text) / 2)) if fits else width
    return [text[:cut].rstrip(), clip(text[cut:].strip(), width)]


def is_new(post, days=30):
    try:
        return (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(post["iso"])).days <= days
    except Exception:
        return False


def clip(s, n):
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def row(i, post):
    """One linked row. `post` is None for the 'read on Medium' fallback card."""
    W = 1000
    d = .1 + i * .15
    if post:
        idx, lines = f"{i + 1:02d}", wrap(post["title"], 74)
        meta = " · ".join([post["date"]] + post["tags"]).upper()
        cta, icon, new = "read", topic(post), is_new(post)
    else:
        idx, lines, meta = "→", ["Read my articles on Medium"], PROFILE.replace("https://", "").upper()
        cta, icon, new = "open", "medium", False
    H = 96 + 26 * (len(lines) - 1)
    ty = 44 if len(lines) == 1 else 40
    my = ty + 26 * (len(lines) - 1) + 28
    title = " ".join(lines)
    paths = "".join(f'<path class="draw" pathLength="100" style="animation-delay:{d + .25 + k * .12:.2f}s" d="{p}"/>'
                    for k, p in enumerate(ICONS[icon]))
    badge = ""
    if new:
        bx = 132 + len(meta) * 12 * .6 + len(meta) * 1.2 + 14
        badge = f"""
    <g class="newb">
      <rect x="{bx:.1f}" y="{my - 13}" width="44" height="18" rx="9" fill="{ACCENT}"/>
      <text x="{bx + 22:.1f}" y="{my}" font-size="10.5" font-weight="700" fill="{BG}" text-anchor="middle" letter-spacing="1.5">NEW</text>
    </g>"""
    css = css_common(H) + f"""
      @keyframes barIn {{ from {{ transform: scaleY(0); }} to {{ transform: scaleY(1); }} }}
      .bar {{ transform-box: fill-box; transform-origin: 50% 0; animation: barIn .6s cubic-bezier(.2,.7,.2,1) {d:.2f}s both; }}
      @keyframes nudge {{ 0%, 60%, 100% {{ transform: translateX(0); }} 75% {{ transform: translateX(5px); }} }}
      .arrow {{ animation: nudge 2.6s ease-in-out {d + .8:.2f}s infinite; }}
      @keyframes draw {{ from {{ stroke-dashoffset: 100; }} to {{ stroke-dashoffset: 0; }} }}
      .draw {{ stroke-dasharray: 100; animation: draw .8s cubic-bezier(.6,0,.2,1) both; }}
      @keyframes newGlow {{ 0%, 100% {{ opacity: .75; }} 50% {{ opacity: 1; }} }}
      .newb {{ animation: newGlow 1.6s ease-in-out infinite; filter: url(#glow); }}"""
    title_svg = "".join(
        f'<text x="132" y="{ty + 26 * k}" font-family="{SANS}" font-size="20" font-weight="650" fill="{TEXT}" letter-spacing="-.3">{esc(ln)}</text>'
        for k, ln in enumerate(lines))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t" font-family="{MONO}">
  <title id="t">{esc(title)} — {esc(meta)}{" — new" if new else ""}</title>
  <defs>
    {defs_common()}
    {card_clip(W, H, 14)}
    <style>{css}{reduced_motion()}
    </style>
  </defs>
  {frame(W, H, 14)}
  <rect class="bar" x="0" y="0" width="4" height="{H}" fill="{ACCENT}" clip-path="url(#card)"/>
  <g class="fade" style="animation-delay:{d:.2f}s">
    <text x="28" y="{H / 2 + 5:.1f}" font-size="15" font-weight="700" fill="{ACCENT}">{esc(idx)}</text>
    <g transform="translate(88 {H / 2:.1f})">
      <circle r="23" fill="{PANEL}" stroke="{BORDER}" stroke-width="1.5"/>
      <g transform="translate(-12 -12)" fill="none" stroke="{ACCENT}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{paths}</g>
    </g>
    {title_svg}
    <text x="132" y="{my}" font-size="12" fill="{MUTED}" letter-spacing="1.2">{esc(meta)}</text>{badge}
    <text x="{W - 28}" y="{H / 2 + 5:.1f}" font-size="14" fill="{ACCENT}" text-anchor="end">{cta} <tspan class="arrow">→</tspan></text>
  </g>
  {overlay(W, H, 14, beam=False)}
</svg>
"""


def readme_block(posts, raw):
    lines = [START]
    entries = posts or [None]
    for i, p in enumerate(entries):
        href = p["link"] if p else PROFILE
        alt = f'{p["title"]} — {p["date"]}' if p else "Read my articles on Medium"
        v = hashlib.sha1((alt + href).encode()).hexdigest()[:8]   # busts GitHub's image cache when a post changes
        lines.append(
            f'<a href="{esc(href)}"><picture>'
            f'<source media="(prefers-color-scheme: light)" srcset="{raw}/writing-{i + 1}-light.svg?v={v}" />'
            f'<img src="{raw}/writing-{i + 1}.svg?v={v}" width="100%" alt="{esc(alt)}" />'
            f'</picture></a>')
    lines.append(END)
    return "\n".join(lines)


def update_readme(path, block):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    pat = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pat.search(text):
        print(f"{path}: no {START} … {END} block, README left unchanged")
        return
    new = pat.sub(lambda _: block, text)
    if new != text:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)
        print(f"{path}: writing block updated")
    else:
        print(f"{path}: writing block unchanged")


def build_live_hero(out_dir):
    """Build the hero with its live status bar as soon as live.json (from build_stats.py)
    and posts.json exist. Doing it here means the hero is built by a step every version of
    the workflow already runs. Never fails the run."""
    if not os.path.exists(os.path.join(out_dir, "live.json")):
        print("no live.json yet; skipping live hero")
        return
    try:
        import build_static
        build_static.write(out_dir, "hero.svg", build_static.hero(build_static.load_live(out_dir)))
    except Exception as e:
        print(f"live hero not built ({e})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="dist")
    ap.add_argument("--readme", default="README.md")
    ap.add_argument("--no-readme", action="store_true")
    ap.add_argument("--raw", default="https://raw.githubusercontent.com/harshagv/harshagv/output")
    ap.add_argument("--sample", action="store_true", help="use sample posts (no network)")
    a = ap.parse_args()
    if a.sample:
        posts = sample_posts()
    else:
        try:
            posts = fetch_posts()
            print(f"feed: {len(posts)} post(s)")
        except Exception as e:  # never fail the workflow over the blog feed
            print(f"feed unavailable ({e}); writing the 'read on Medium' card instead")
            posts = []
    for i, p in enumerate(posts or [None]):
        save_pair(os.path.join(a.out_dir, f"writing-{i + 1}.svg"), row(i, p))
    with open(os.path.join(a.out_dir, "posts.json"), "w", encoding="utf-8") as f:   # feeds the hero status bar
        json.dump(posts, f, indent=2)
    build_live_hero(a.out_dir)
    if not a.no_readme:
        update_readme(a.readme, readme_block(posts, a.raw.rstrip("/")))


if __name__ == "__main__":
    main()
