#!/usr/bin/env python3
"""
NEXUS 2090 Automated Asset Generator
Fetches live GitHub REST API data for akshayXT and renders NEXUS 2090 SVG telemetry cards.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "akshayxt")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_DIR = Path(__file__).resolve().parent.parent / "assets" / "generated"


def gh_get(url: str) -> dict | list:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "NEXUS-2090-Generator",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_github_data() -> tuple[dict, list[dict]]:
    user = gh_get(f"https://api.github.com/users/{USERNAME}")
    repos = gh_get(f"https://api.github.com/users/{USERNAME}/repos?sort=updated&per_page=100")
    return user, repos


def render_live_stats(user: dict, repos: list[dict], now_utc: datetime, now_ist: datetime) -> str:
    public_repos = user.get("public_repos", len(repos))
    followers = user.get("followers", 0)
    following = user.get("following", 0)
    total_stars = sum(r.get("stargazers_count", 0) for r in repos)
    total_forks = sum(r.get("forks_count", 0) for r in repos)

    lang_counts: dict[str, int] = {}
    for r in repos:
        lang = r.get("language")
        if lang:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1
    top_langs = sorted(lang_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    top_lang_str = " · ".join(f"{k} ({v})" for k, v in top_langs) if top_langs else "N/A"

    ts_utc = now_utc.strftime("%Y-%m-%d %H:%M UTC")
    ts_ist = now_ist.strftime("%Y-%m-%d %H:%M IST")

    return f"""<svg width="860" height="260" viewBox="0 0 860 260" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="NEXUS 2090 Live GitHub Intelligence">
  <rect width="860" height="260" rx="12" fill="#050816"/>
  <rect x="0.5" y="0.5" width="859" height="259" rx="11.5" stroke="#00F5FF" stroke-opacity="0.28"/>
  <rect x="1" y="1" width="858" height="38" rx="11" fill="#0B1020"/>
  <text x="24" y="25" fill="#00F5FF" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12" font-weight="700" letter-spacing="1.5">
    LIVE GITHUB INTELLIGENCE // @{html.escape(USERNAME.upper())}
  </text>
  <text x="836" y="25" text-anchor="end" fill="#94A3B8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11">
    SYNCED: {ts_ist} ({ts_utc})
  </text>

  <g font-family="ui-monospace, SFMono-Regular, Menlo, monospace">
    <rect x="24" y="56" width="152" height="86" rx="8" fill="#0B1020" stroke="#8A2BE2" stroke-opacity="0.45"/>
    <text x="38" y="80" fill="#94A3B8" font-size="11">PUBLIC REPOS</text>
    <text x="38" y="120" fill="#00F5FF" font-size="28" font-weight="700">{public_repos}</text>

    <rect x="190" y="56" width="152" height="86" rx="8" fill="#0B1020" stroke="#00F5FF" stroke-opacity="0.35"/>
    <text x="204" y="80" fill="#94A3B8" font-size="11">TOTAL STARS</text>
    <text x="204" y="120" fill="#00FF9C" font-size="28" font-weight="700">{total_stars}</text>

    <rect x="356" y="56" width="152" height="86" rx="8" fill="#0B1020" stroke="#8A2BE2" stroke-opacity="0.45"/>
    <text x="370" y="80" fill="#94A3B8" font-size="11">TOTAL FORKS</text>
    <text x="370" y="120" fill="#A855F7" font-size="28" font-weight="700">{total_forks}</text>

    <rect x="522" y="56" width="152" height="86" rx="8" fill="#0B1020" stroke="#00F5FF" stroke-opacity="0.35"/>
    <text x="536" y="80" fill="#94A3B8" font-size="11">FOLLOWERS</text>
    <text x="536" y="120" fill="#E5E7EB" font-size="28" font-weight="700">{followers}</text>

    <rect x="688" y="56" width="148" height="86" rx="8" fill="#0B1020" stroke="#8A2BE2" stroke-opacity="0.45"/>
    <text x="702" y="80" fill="#94A3B8" font-size="11">FOLLOWING</text>
    <text x="702" y="120" fill="#E5E7EB" font-size="28" font-weight="700">{following}</text>
  </g>

  <rect x="24" y="160" width="812" height="76" rx="8" fill="#0B1020" stroke="#00F5FF" stroke-opacity="0.2"/>
  <text x="40" y="186" fill="#00F5FF" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" letter-spacing="1.2">
    TOP REPOSITORY LANGUAGES (PUBLIC REPOS)
  </text>
  <text x="40" y="216" fill="#E5E7EB" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13">
    {html.escape(top_lang_str)}
  </text>
</svg>
"""


def render_live_projects(repos: list[dict], now_ist: datetime) -> str:
    ranked = sorted(
        [r for r in repos if not r.get("fork")],
        key=lambda r: (r.get("stargazers_count", 0), r.get("pushed_at", "")),
        reverse=True,
    )[:5]

    rows = []
    y = 76
    for idx, r in enumerate(ranked, 1):
        name = html.escape(r.get("name", ""))
        lang = html.escape(r.get("language") or "Multi")
        stars = r.get("stargazers_count", 0)
        forks = r.get("forks_count", 0)
        updated = (r.get("pushed_at") or "")[:10]
        desc = (r.get("description") or "No description set on GitHub").strip()
        if len(desc) > 58:
            desc = desc[:55] + "..."
        desc = html.escape(desc)
        rows.append(
            f'<rect x="24" y="{y - 22}" width="812" height="44" rx="6" fill="#0B1020" stroke="#1E293B"/>'
            f'<text x="38" y="{y + 5}" fill="#00F5FF" font-size="13" font-weight="700">0{idx}. {name}</text>'
            f'<text x="245" y="{y + 5}" fill="#94A3B8" font-size="12">{desc}</text>'
            f'<text x="680" y="{y + 5}" fill="#A855F7" font-size="12">{lang}</text>'
            f'<text x="765" y="{y + 5}" fill="#00FF9C" font-size="12">★ {stars} · {updated}</text>'
        )
        y += 54

    ts_ist = now_ist.strftime("%Y-%m-%d %H:%M IST")
    return f"""<svg width="860" height="340" viewBox="0 0 860 340" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="NEXUS 2090 Live Project Intelligence">
  <rect width="860" height="340" rx="12" fill="#050816"/>
  <rect x="0.5" y="0.5" width="859" height="339" rx="11.5" stroke="#8A2BE2" stroke-opacity="0.35"/>
  <rect x="1" y="1" width="858" height="38" rx="11" fill="#0B1020"/>
  <text x="24" y="25" fill="#A855F7" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12" font-weight="700" letter-spacing="1.5">
    LIVE PROJECT INTELLIGENCE // TOP NON-FORK REPOSITORIES
  </text>
  <text x="836" y="25" text-anchor="end" fill="#94A3B8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11">
    UPDATED: {ts_ist}
  </text>
  <g font-family="ui-monospace, SFMono-Regular, Menlo, monospace">
    {"".join(rows)}
  </g>
</svg>
"""


def render_telemetry_clock(repos: list[dict], now_utc: datetime, now_ist: datetime) -> str:
    latest = sorted(repos, key=lambda r: r.get("pushed_at", ""), reverse=True)[:3]
    lines = []
    y = 124
    for r in latest:
        name = html.escape(r.get("name", ""))
        pushed = (r.get("pushed_at") or "")[:19].replace("T", " ") + " UTC"
        lines.append(
            f'<text x="36" y="{y}" fill="#E5E7EB" font-size="12">▸ {name:<24} | LAST PUSH: {pushed}</text>'
        )
        y += 24

    return f"""<svg width="860" height="210" viewBox="0 0 860 210" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="NEXUS 2090 Real-Time Telemetry Sync">
  <rect width="860" height="210" rx="12" fill="#050816"/>
  <rect x="0.5" y="0.5" width="859" height="209" rx="11.5" stroke="#00FF9C" stroke-opacity="0.3"/>
  <rect x="1" y="1" width="858" height="36" rx="11" fill="#0B1020"/>
  <text x="24" y="23" fill="#00FF9C" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12" font-weight="700" letter-spacing="1.4">
    REAL-TIME TELEMETRY SYNC // SCHEDULED ACTION SNAPSHOT
  </text>
  <g font-family="ui-monospace, SFMono-Regular, Menlo, monospace">
    <text x="36" y="66" fill="#00F5FF" font-size="13">IST CLOCK : {now_ist.strftime("%Y-%m-%d %H:%M:%S IST")}   |   UTC CLOCK : {now_utc.strftime("%Y-%m-%d %H:%M:%S UTC")}</text>
    <text x="36" y="96" fill="#94A3B8" font-size="11">RECENTLY UPDATED REPOSITORIES (LIVE GITHUB API):</text>
    {"".join(lines)}
  </g>
</svg>
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["all", "stats", "activity"], default="all")
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    now_utc = datetime.now(timezone.utc)
    now_ist = now_utc + timedelta(hours=5, minutes=30)

    user, repos = fetch_github_data()

    if args.mode in ("all", "stats"):
        (OUT_DIR / "live-stats.svg").write_text(render_live_stats(user, repos, now_utc, now_ist), encoding="utf-8")
        (OUT_DIR / "live-projects.svg").write_text(render_live_projects(repos, now_ist), encoding="utf-8")

    if args.mode in ("all", "activity"):
        (OUT_DIR / "telemetry-clock.svg").write_text(render_telemetry_clock(repos, now_utc, now_ist), encoding="utf-8")

    print(f"Generated NEXUS 2090 SVG assets in {OUT_DIR} (mode={args.mode})")


if __name__ == "__main__":
    main()
