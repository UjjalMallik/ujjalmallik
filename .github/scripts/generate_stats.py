#!/usr/bin/env python3
"""Regenerate assets/stats.svg from the GitHub API. No third-party services."""
import json
import math
import os
import random
import urllib.request

USER = "UjjalMallik"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"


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


def bars(x0, y_base, n, w, gap, maxh, colors, seed=31):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        h = maxh * (0.25 + 0.75 * abs(math.sin(i * 0.55)) * rnd.uniform(0.55, 1.0))
        x = x0 + i * (w + gap)
        out.append(
            f'<rect class="bar" x="{x:.0f}" y="{y_base-h:.0f}" width="{w}" height="{h:.0f}" '
            f'rx="{w/2}" fill="{colors[i % len(colors)]}" opacity="0.9" '
            f'style="animation-delay:{(i % 12) * 0.12:.2f}s;animation-duration:{1.1 + (i % 5) * 0.18:.2f}s"/>'
        )
    return "\n".join(out)


def main():
    user = api(f"/users/{USER}")
    repos = api(f"/users/{USER}/repos?per_page=100&type=owner")
    stars = sum(r["stargazers_count"] for r in repos)
    forks = sum(r["forks_count"] for r in repos)
    blocks = [
        (stars, "Total Stars", "#fbbf24"),
        (forks, "Total Forks", "#22d3ee"),
        (user["followers"], "Followers", "#818cf8"),
        (user["following"], "Following", "#38bdf8"),
    ]
    parts = []
    for i, (val, label, color) in enumerate(blocks):
        x = 70 + i * 228
        parts.append(
            f'<text x="{x+84}" y="128" text-anchor="middle" font-size="52" font-weight="800" fill="{color}">{val}</text>'
            f'<text x="{x+84}" y="164" text-anchor="middle" font-size="17.5" fill="#94a3b8">{label}</text>'
            f'<rect x="{x+34}" y="182" width="100" height="4" rx="2" fill="{color}" opacity=".65"/>'
        )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="260" viewBox="0 0 1000 260" role="img" aria-label="GitHub stats for {USER}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#0b1220"/><stop offset="1" stop-color="#141d36"/>
</linearGradient>
<linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
<stop offset="0" stop-color="#22d3ee"/><stop offset=".55" stop-color="#818cf8"/><stop offset="1" stop-color="#fbbf24"/>
</linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
<path d="M40 0H0V40" fill="none" stroke="#38bdf8" stroke-width="1" opacity=".06"/>
</pattern>
<style>text{{font-family:{FONT}}}
.bar{{transform-box:fill-box;transform-origin:50% 100%;animation:eq 1.3s ease-in-out infinite alternate}}
@keyframes eq{{from{{transform:scaleY(.35)}}to{{transform:scaleY(1)}}}}
</style>
</defs>
<rect width="1000" height="260" rx="26" fill="url(#bg)"/>
<rect width="1000" height="260" rx="26" fill="url(#grid)"/>
<rect x="1" y="1" width="998" height="258" rx="25" fill="none" stroke="url(#accent)" stroke-opacity=".55" stroke-width="2"/>
<text x="56" y="58" font-size="24" font-weight="800" fill="#f1f5f9">GitHub <tspan fill="url(#accent)">at a Glance</tspan></text>
<text x="944" y="58" text-anchor="end" font-size="15" fill="#64748b">auto-updated daily by GitHub Actions</text>
{''.join(parts)}
<g opacity=".7">{bars(56, 238, 58, 6, 9.6, 26, ["#22d3ee", "#818cf8", "#fbbf24"])}</g>
</svg>
"""
    out = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "stats.svg")
    with open(os.path.normpath(out), "w") as f:
        f.write(svg)
    print(f"stats: stars={stars} forks={forks} followers={user['followers']} following={user['following']}")


if __name__ == "__main__":
    main()
