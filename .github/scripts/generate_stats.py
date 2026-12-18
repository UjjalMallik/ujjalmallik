#!/usr/bin/env python3
"""Regenerate Nothing-style stats widgets (assets/stats.svg + stats-light.svg).

Self-hosted: numbers come from the GitHub API (full pagination) and are
rendered in the same 5x7 dot-matrix vector font as the rest of the profile.
"""
import datetime
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dotmatrix import render as dm  # noqa: E402

USER = "UjjalMallik"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
RED = "#D71921"
DARK = dict(surface="#0A0A0B", grid="#1C1C1F", border="#2A2A2E", ink="#F4F4F0", muted="#8E8E93")
LIGHT = dict(surface="#F7F7F4", grid="#E0E0DC", border="#D2D2CC", ink="#0B0B0C", muted="#66666B")


def api(path):
    req = urllib.request.Request(
        f"https://api.github.com{path}",
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": f"{USER}-profile-stats",
            **({"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"}
               if os.environ.get("GITHUB_TOKEN") else {}),
        },
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def all_repos():
    repos, page = [], 1
    while True:
        batch = api(f"/users/{USER}/repos?per_page=100&type=owner&page={page}")
        repos.extend(batch)
        if len(batch) < 100:
            return repos
        page += 1


def stats_svg(p, stars, forks, followers, following, updated):
    blocks = [(stars, "STARS"), (forks, "FORKS"),
              (followers, "FOLLOWERS"), (following, "FOLLOWING")]
    parts = []
    for i, (val, label) in enumerate(blocks):
        x = 44 + i * 208
        if i:
            parts.append(f'<line x1="{x-24}" y1="104" x2="{x-24}" y2="208" stroke="{p["border"]}"/>')
        parts.append(dm(str(val), x, 112, pitch=9.5, fill=p["ink"]))
        parts.append(f'<text x="{x+2}" y="212" font-size="14.5" fill="{p["muted"]}">{label}</text>')
    label = (f'<circle cx="49" cy="47" r="5" fill="{RED}"/>'
             + dm("03 / ACTIVITY", 68, 30, pitch=4.6, fill=p["ink"]))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="248" viewBox="0 0 900 248" role="img" aria-label="GitHub stats for {USER}">
<defs>
<pattern id="dots" width="12" height="12" patternUnits="userSpaceOnUse">
<circle cx="1" cy="1" r="0.8" fill="{p['grid']}"/>
</pattern>
<style>text{{font-family:{MONO};letter-spacing:.14em}}
.pulse{{animation:pulse 2.2s ease-in-out infinite}}
@keyframes pulse{{0%,100%{{opacity:.25}}50%{{opacity:1}}}}
</style>
</defs>
<rect width="900" height="248" rx="20" fill="{p['surface']}" stroke="{p['border']}"/>
<rect width="900" height="248" rx="20" fill="url(#dots)"/>
{label}
<circle cx="512" cy="47" r="5.5" fill="{RED}" class="pulse"/>
<text x="856" y="53" text-anchor="end" font-size="14" fill="{p['muted']}">SYNCED · UPDATED {updated} UTC</text>
{''.join(parts)}
</svg>
"""


def main():
    user = api(f"/users/{USER}")
    repos = all_repos()
    stars = sum(r["stargazers_count"] for r in repos)
    forks = sum(r["forks_count"] for r in repos)
    updated = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    assets = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "assets"))
    for name, palette in [("stats.svg", DARK), ("stats-light.svg", LIGHT)]:
        svg = stats_svg(palette, stars, forks, user["followers"], user["following"], updated)
        with open(os.path.join(assets, name), "w") as f:
            f.write(svg)
    print(f"stats: stars={stars} forks={forks} followers={user['followers']} "
          f"following={user['following']} public_repos={user['public_repos']} updated={updated}")


if __name__ == "__main__":
    main()
