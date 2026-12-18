#!/usr/bin/env python3
"""Regenerate assets/stats.svg + assets/stats-light.svg from the GitHub API.

Self-hosted: no third-party stats services. Handles repo pagination so
Total Stars / Total Forks stay accurate as the account grows.
"""
import datetime
import json
import os
import urllib.request

USER = "UjjalMallik"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',system-ui,Helvetica,Arial,sans-serif"
DARK = dict(surface="#161b22", border="#30363d", text="#e6edf3", muted="#8b949e")
LIGHT = dict(surface="#f6f8fa", border="#d0d7de", text="#1f2328", muted="#656d76")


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
    blocks = [(stars, "Total Stars"), (forks, "Total Forks"),
              (followers, "Followers"), (following, "Following")]
    parts = []
    for i, (val, label) in enumerate(blocks):
        x = 48 + i * 208
        parts.append(
            f'<text x="{x}" y="140" font-size="40" font-weight="700" fill="{p["text"]}">{val}</text>'
            f'<text x="{x}" y="170" font-size="16" fill="{p["muted"]}">{label}</text>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="240" viewBox="0 0 900 240" role="img" aria-label="GitHub stats for {USER}">
<defs><style>text{{font-family:{FONT}}}</style></defs>
<rect width="900" height="240" rx="12" fill="{p['surface']}" stroke="{p['border']}"/>
<text x="48" y="56" font-size="24" font-weight="700" fill="{p['text']}">GitHub at a Glance</text>
<text x="852" y="56" text-anchor="end" font-size="14.5" fill="{p['muted']}">Updated {updated} UTC</text>
<line x1="48" y1="80" x2="852" y2="80" stroke="{p['border']}"/>
{''.join(parts)}
<text x="48" y="212" font-size="14.5" fill="{p['muted']}">Auto-updated daily by GitHub Actions</text>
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
