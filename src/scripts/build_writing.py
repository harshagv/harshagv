#!/usr/bin/env python3
"""Latest Medium posts as animated row cards, plus the README block that links them.

    python src/scripts/build_writing.py --out-dir dist --readme README.md \
        --raw https://raw.githubusercontent.com/harshagv/harshagv/output
    python src/scripts/build_writing.py --sample --out-dir /tmp/prev --no-readme

Writes writing-1.svg … writing-N.svg (each with a -light twin) and rewrites the
README between <!-- WRITING:START --> and <!-- WRITING:END --> so every row links
to its post. Never fails the workflow: if the feed can't be read or is empty, a
single "read on Medium" card is written instead. Pure stdlib.
"""
import argparse
import email.utils
import hashlib
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(__file__))
from theme import (ACCENT, MONO, MUTED, SANS, TEXT, card_clip, css_common,  # noqa: E402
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
        date = email.utils.parsedate_to_datetime(when).strftime("%b %d, %Y") if when else ""
        tags = [c.text.strip() for c in item.findall("category") if c.text][:3]
        if title:
            posts.append({"title": title, "link": link, "date": date, "tags": tags})
    return posts[:MAX_POSTS]


def sample_posts():
    return [
        {"title": "Hardening Kubernetes with eBPF: runtime detection that actually scales",
         "link": PROFILE, "date": "Nov 18, 2026", "tags": ["kubernetes", "ebpf", "security"]},
        {"title": "Zero Trust for multi-cloud: identity is the new perimeter",
         "link": PROFILE, "date": "Oct 02, 2026", "tags": ["zero-trust", "aws", "azure"]},
        {"title": "Shift-left without the friction: a pragmatic secure SDLC",
         "link": PROFILE, "date": "Aug 21, 2026", "tags": ["devsecops", "appsec"]},
    ]


def clip(s, n):
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def row(i, post):
    """One linked row. `post` is None for the 'read on Medium' fallback card."""
    W, H = 1000, 96
    d = .1 + i * .15
    if post:
        idx, title = f"{i + 1:02d}", clip(post["title"], 70)
        meta = " · ".join([post["date"]] + post["tags"]).upper()
        cta = "read"
    else:
        idx, title, meta, cta = "→", "Read my articles on Medium", PROFILE.replace("https://", "").upper(), "open"
    css = css_common(H) + f"""
      @keyframes barIn {{ from {{ transform: scaleY(0); }} to {{ transform: scaleY(1); }} }}
      .bar {{ transform-box: fill-box; transform-origin: 50% 0; animation: barIn .6s cubic-bezier(.2,.7,.2,1) {d:.2f}s both; }}
      @keyframes nudge {{ 0%, 60%, 100% {{ transform: translateX(0); }} 75% {{ transform: translateX(5px); }} }}
      .arrow {{ animation: nudge 2.6s ease-in-out {d + .8:.2f}s infinite; }}"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t" font-family="{MONO}">
  <title id="t">{esc(title)} — {esc(meta)}</title>
  <defs>
    {defs_common()}
    {card_clip(W, H, 14)}
    <style>{css}{reduced_motion()}
    </style>
  </defs>
  {frame(W, H, 14)}
  <rect class="bar" x="0" y="0" width="4" height="{H}" fill="{ACCENT}" clip-path="url(#card)"/>
  <g class="fade" style="animation-delay:{d:.2f}s">
    <text x="28" y="44" font-size="15" font-weight="700" fill="{ACCENT}">{esc(idx)}</text>
    <text x="72" y="44" font-family="{SANS}" font-size="20" font-weight="650" fill="{TEXT}" letter-spacing="-.3">{esc(title)}</text>
    <text x="72" y="72" font-size="12" fill="{MUTED}" letter-spacing="1.2">{esc(meta)}</text>
    <text x="{W - 28}" y="52" font-size="14" fill="{ACCENT}" text-anchor="end">{cta} <tspan class="arrow">→</tspan></text>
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
    if not a.no_readme:
        update_readme(a.readme, readme_block(posts, a.raw.rstrip("/")))


if __name__ == "__main__":
    main()
