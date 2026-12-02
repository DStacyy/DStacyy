"""Generate 3 responsive Day & Night GitHub Activity chart SVGs for DStacyy.

Outputs (individual cards so GitHub <div align="center"> wraps them on mobile):
  - assets/activity-streak-{day,night}.svg
  - assets/activity-flow-{day,night}.svg
  - assets/activity-langs-{day,night}.svg
"""

from __future__ import annotations

import datetime as dt
import json
import os
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Tuple

USERNAME = os.environ.get("GITHUB_USERNAME", "DStacyy")
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""

CARD_W, CARD_H = 290, 196
CARD_PAD = 4

THEMES: Dict[str, Dict[str, Any]] = {
    "day": {
        "bg_card": "#FFFFFF",
        "border": "#D4E0EC",
        "accent_soft": "#243B61",
        "pulse": "#0284C7",
        "pulse_glow": "#38BDF8",
        "text_main": "#0D1424",
        "text_muted": "#52627A",
        "grid": "#E4ECF5",
        "area_top": "#0D1424",
        "area_bot": "#FFFFFF",
        "bar_bg": "#E6EEF7",
        "lang_palette": ["#0D1424", "#0284C7", "#4F46E5", "#64748B", "#94A3B8"],
    },
    "night": {
        "bg_card": "#111C33",
        "border": "#223457",
        "accent_soft": "#CBD5E1",
        "pulse": "#FFE600",
        "pulse_glow": "#38BDF8",
        "text_main": "#F8FAFC",
        "text_muted": "#94A3B8",
        "grid": "#1B2942",
        "area_top": "#38BDF8",
        "area_bot": "#111C33",
        "bar_bg": "#1A2742",
        "lang_palette": ["#FFFFFF", "#38BDF8", "#FFE600", "#818CF8", "#64748B"],
    },
}

FONT_STYLE = """
    <style>
      text {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
      }
      .mono {
        font-family: ui-monospace, SFMono-Regular, 'Cascadia Code', Consolas, monospace;
      }
    </style>
"""


def http_json(url: str, method: str = "GET", body: Dict[str, Any] | None = None, token: str = "") -> Any:
    headers = {
        "User-Agent": f"{USERNAME}-readme-activity-generator",
        "Accept": "application/vnd.github+json",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def compute_streaks(days: List[Tuple[str, int]]) -> Tuple[int, int]:
    longest = 0
    run = 0
    for _, cnt in days:
        if cnt > 0:
            run += 1
            if run > longest:
                longest = run
        else:
            run = 0

    current = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx][1] == 0:
        idx -= 1
    while idx >= 0 and days[idx][1] > 0:
        current += 1
        idx -= 1
    return current, longest


def fetch_graphql_stats() -> Dict[str, Any] | None:
    if not TOKEN:
        return None
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
        repositories(first: 40, ownerAffiliations: OWNER, isFork: false, orderBy: {field: PUSHED_AT, direction: DESC}) {
          nodes {
            languages(first: 6, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name }
              }
            }
          }
        }
      }
    }
    """
    try:
        res = http_json(
            "https://api.github.com/graphql",
            method="POST",
            body={"query": query, "variables": {"login": USERNAME}},
            token=TOKEN,
        )
        user = res.get("data", {}).get("user")
        if not user:
            return None
        cal = user["contributionsCollection"]["contributionCalendar"]
        all_days: List[Tuple[str, int]] = []
        for week in cal["weeks"]:
            for d in week["contributionDays"]:
                all_days.append((d["date"], int(d["contributionCount"])))
        current_streak, longest_streak = compute_streaks(all_days)
        last_30 = [cnt for _, cnt in all_days[-30:]]

        lang_totals: Dict[str, int] = {}
        for repo in user["repositories"]["nodes"]:
            for edge in repo["languages"]["edges"]:
                name = edge["node"]["name"]
                lang_totals[name] = lang_totals.get(name, 0) + int(edge["size"])

        top_langs = sorted(lang_totals.items(), key=lambda x: x[1], reverse=True)[:5]
        return {
            "total_contributions": int(cal["totalContributions"]),
            "current_streak": current_streak,
            "longest_streak": longest_streak,
            "daily_series": last_30,
            "top_languages": top_langs,
            "source": "live",
        }
    except Exception as exc:
        print(f"GraphQL fetch skipped ({exc}); trying public REST API...")
        return None


def fetch_public_rest_stats() -> Dict[str, Any]:
    lang_totals: Dict[str, int] = {}
    daily_counts: Dict[str, int] = {}
    today = dt.date.today()
    for i in range(30):
        d = (today - dt.timedelta(days=29 - i)).isoformat()
        daily_counts[d] = 0

    try:
        repos = http_json(f"https://api.github.com/users/{USERNAME}/repos?per_page=30&sort=pushed")
        for r in repos:
            if r.get("fork"):
                continue
            lang = r.get("language")
            size = int(r.get("size") or 1)
            if lang:
                lang_totals[lang] = lang_totals.get(lang, 0) + size
    except Exception as exc:
        print(f"Public repos fetch warning: {exc}")

    total_events = 0
    try:
        events = http_json(f"https://api.github.com/users/{USERNAME}/events/public?per_page=100")
        for ev in events:
            created = (ev.get("created_at") or "")[:10]
            if created in daily_counts:
                weight = 1
                if ev.get("type") == "PushEvent":
                    weight = max(1, len(ev.get("payload", {}).get("commits", [])))
                daily_counts[created] += weight
                total_events += weight
    except Exception as exc:
        print(f"Public events fetch warning: {exc}")

    ordered_days = sorted(daily_counts.items())
    current_streak, longest_streak = compute_streaks(ordered_days)
    series = [cnt for _, cnt in ordered_days]

    if not lang_totals:
        lang_totals = {"Python": 52, "JavaScript": 22, "Rust": 12, "PHP": 9, "HTML": 5}
    top_langs = sorted(lang_totals.items(), key=lambda x: x[1], reverse=True)[:5]

    return {
        "total_contributions": total_events,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "daily_series": series,
        "top_languages": top_langs,
        "source": "public",
    }


def smooth_curve_path(points: List[Tuple[float, float]]) -> str:
    if not points:
        return ""
    if len(points) == 1:
        return f"M {points[0][0]:.1f},{points[0][1]:.1f}"
    d = [f"M {points[0][0]:.1f},{points[0][1]:.1f}"]
    for i in range(len(points) - 1):
        p0 = points[max(0, i - 1)]
        p1 = points[i]
        p2 = points[i + 1]
        p3 = points[min(len(points) - 1, i + 2)]
        cp1x = p1[0] + (p2[0] - p0[0]) / 6.0
        cp1y = p1[1] + (p2[1] - p0[1]) / 6.0
        cp2x = p2[0] - (p3[0] - p1[0]) / 6.0
        cp2y = p2[1] - (p3[1] - p1[1]) / 6.0
        d.append(f"C {cp1x:.1f},{cp1y:.1f} {cp2x:.1f},{cp2y:.1f} {p2[0]:.1f},{p2[1]:.1f}")
    return " ".join(d)


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def build_streak_card(stats: Dict[str, Any], theme_name: str) -> str:
    t = THEMES[theme_name]
    cur_streak = stats["current_streak"]
    max_streak = stats["longest_streak"]
    total_contrib = stats["total_contributions"]
    updated = dt.datetime.now(dt.timezone.utc).strftime("%d %b %Y")

    ring_r = 34.0
    ring_c = 2.0 * 3.14159 * ring_r
    streak_ratio = min(1.0, (cur_streak / max(7.0, float(max_streak or 7)))) if cur_streak > 0 else 0.15
    ring_offset = ring_c * (1.0 - streak_ratio)

    cw, ch = CARD_W - CARD_PAD * 2, CARD_H - CARD_PAD * 2
    return f"""<svg width="{CARD_W}" height="{CARD_H}" viewBox="0 0 {CARD_W} {CARD_H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="GitHub Activity Streak">
  <defs>{FONT_STYLE}  </defs>
  <g transform="translate({CARD_PAD}, {CARD_PAD})">
  <rect x="0.75" y="0.75" width="{cw - 1.5}" height="{ch - 1.5}" fill="{t['bg_card']}" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="0" y="0" width="48" height="3" fill="{t['pulse']}"/>
  <text x="20" y="30" class="mono" font-size="10.5" font-weight="700" letter-spacing="1.1" fill="{t['text_muted']}">ACTIVITY STREAK</text>
  <rect x="{cw - 24}" y="22" width="6" height="6" fill="{t['pulse']}">
    <animate attributeName="opacity" values="0.35;1;0.35" dur="2.4s" repeatCount="indefinite"/>
  </rect>

  <g transform="translate(68, 92)">
    <circle cx="0" cy="0" r="{ring_r:.0f}" fill="none" stroke="{t['bar_bg']}" stroke-width="6.5"/>
    <circle cx="0" cy="0" r="{ring_r:.0f}" fill="none" stroke="{t['pulse']}" stroke-width="6.5"
            stroke-linecap="butt" stroke-dasharray="{ring_c:.1f}" stroke-dashoffset="{ring_offset:.1f}"
            transform="rotate(-90)">
      <animate attributeName="stroke-dashoffset" values="{ring_c:.1f};{ring_offset:.1f}" dur="1.4s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>
    </circle>
    <text x="0" y="6" text-anchor="middle" font-size="23" font-weight="800" fill="{t['text_main']}">{cur_streak}</text>
    <text x="0" y="20" text-anchor="middle" font-size="9" font-weight="700" fill="{t['text_muted']}">DAYS</text>
  </g>

  <text x="128" y="76" font-size="11" fill="{t['text_muted']}">Longest Streak</text>
  <text x="128" y="96" font-size="18" font-weight="800" fill="{t['text_main']}">{max_streak} <tspan font-size="11.5" font-weight="500" fill="{t['text_muted']}">days</tspan></text>

  <text x="128" y="120" font-size="11" fill="{t['text_muted']}">Contributions</text>
  <text x="128" y="140" font-size="18" font-weight="800" fill="{t['text_main']}">{total_contrib:,}</text>

  <line x1="20" y1="158" x2="{cw - 20}" y2="158" stroke="{t['grid']}" stroke-width="1"/>
  <text x="20" y="176" class="mono" font-size="10" fill="{t['text_muted']}">@{esc(USERNAME)} · {updated}</text>
  </g>
</svg>
"""


def build_flow_card(stats: Dict[str, Any], theme_name: str) -> str:
    t = THEMES[theme_name]
    is_night = theme_name == "night"
    series: List[int] = stats["daily_series"] or [0] * 30
    max_val = max(max(series), 1)

    gx0, gy0, gw, gh = 20.0, 52.0, 245.0, 96.0
    n = len(series)
    pts: List[Tuple[float, float]] = []
    for i, val in enumerate(series):
        x = gx0 + (i / max(1, n - 1)) * gw
        ratio = val / max_val if max(series) > 0 else 0.14
        y = gy0 + gh - (ratio * (gh - 14.0)) - 5.0
        pts.append((x, y))

    line_d = smooth_curve_path(pts)
    area_d = f"{line_d} L {pts[-1][0]:.1f},{gy0 + gh:.1f} L {pts[0][0]:.1f},{gy0 + gh:.1f} Z"

    grid_lines = "\n".join(
        f'  <line x1="{gx0:.0f}" y1="{gy0 + gh * frac:.1f}" x2="{gx0 + gw:.0f}" y2="{gy0 + gh * frac:.1f}" '
        f'stroke="{t["grid"]}" stroke-width="1" stroke-dasharray="3 4"/>'
        for frac in (0.0, 0.5, 1.0)
    )

    cw, ch = CARD_W - CARD_PAD * 2, CARD_H - CARD_PAD * 2
    return f"""<svg width="{CARD_W}" height="{CARD_H}" viewBox="0 0 {CARD_W} {CARD_H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="30-Day Commit Flow">
  <defs>
    {FONT_STYLE}
    <linearGradient id="areaGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['area_top']}" stop-opacity="{'0.34' if is_night else '0.18'}"/>
      <stop offset="100%" stop-color="{t['area_bot']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="flowStroke" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent_soft']}" stop-opacity="0.7"/>
      <stop offset="50%" stop-color="{t['pulse']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['accent_soft']}" stop-opacity="0.7"/>
      <animate attributeName="x1" values="-100%;100%" dur="4.2s" repeatCount="indefinite"/>
      <animate attributeName="x2" values="0%;200%" dur="4.2s" repeatCount="indefinite"/>
    </linearGradient>
    <radialGradient id="beadGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['pulse']}" stop-opacity="1"/>
      <stop offset="45%" stop-color="{t['pulse_glow']}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{t['pulse_glow']}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <g transform="translate({CARD_PAD}, {CARD_PAD})">
  <rect x="0.75" y="0.75" width="{cw - 1.5}" height="{ch - 1.5}" fill="{t['bg_card']}" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="0" y="0" width="48" height="3" fill="{t['pulse_glow']}"/>
  <text x="20" y="30" class="mono" font-size="10.5" font-weight="700" letter-spacing="1.1" fill="{t['text_muted']}">30-DAY COMMIT FLOW</text>
  <text x="{cw - 20}" y="30" text-anchor="end" class="mono" font-size="10" fill="{t['text_muted']}">peak {max(series)}/d</text>

{grid_lines}
  <path d="{area_d}" fill="url(#areaGrad)"/>
  <path id="activityCurve" d="{line_d}" fill="none" stroke="url(#flowStroke)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
  <g>
    <circle r="9" fill="url(#beadGlow)" opacity="0.9"/>
    <circle r="3" fill="{t['pulse']}"/>
    <animateMotion dur="4.8s" repeatCount="indefinite" calcMode="spline" keyTimes="0;1" keySplines="0.4 0 0.2 1">
      <mpath href="#activityCurve"/>
    </animateMotion>
  </g>

  <text x="20" y="174" class="mono" font-size="10" fill="{t['text_muted']}">30d ago</text>
  <text x="{cw - 20}" y="174" text-anchor="end" class="mono" font-size="10" fill="{t['text_muted']}">today</text>
  </g>
</svg>
"""


def build_langs_card(stats: Dict[str, Any], theme_name: str) -> str:
    t = THEMES[theme_name]
    top_langs: List[Tuple[str, int]] = stats["top_languages"]
    lang_sum = sum(v for _, v in top_langs) or 1
    palette = t["lang_palette"]

    cw, ch = CARD_W - CARD_PAD * 2, CARD_H - CARD_PAD * 2
    bx0, by0, bw, bh = 20.0, 48.0, cw - 40.0, 10.0
    bar_rects = []
    rows = []
    cx = bx0
    for idx, (lang_name, size) in enumerate(top_langs[:4]):
        pct = (size / lang_sum) * 100.0
        seg_w = max(5.0, (size / lang_sum) * bw)
        if idx == len(top_langs[:4]) - 1:
            seg_w = max(0.0, (bx0 + bw) - cx)
        col = palette[idx % len(palette)]
        bar_rects.append(f'    <rect x="{cx:.1f}" y="{by0:.1f}" width="{seg_w:.1f}" height="{bh:.1f}" fill="{col}"/>')
        cx += seg_w

        ry = 84 + idx * 24
        rows.append(
            f'  <rect x="21" y="{ry - 8}" width="7" height="7" fill="{col}"/>'
            f'<text x="36" y="{ry}" font-size="12.5" font-weight="600" fill="{t["text_main"]}">{esc(lang_name)}</text>'
            f'<text x="{cw - 20}" y="{ry}" text-anchor="end" class="mono" font-size="11.5" fill="{t["text_muted"]}">{pct:.1f}%</text>'
        )

    return f"""<svg width="{CARD_W}" height="{CARD_H}" viewBox="0 0 {CARD_W} {CARD_H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Top Languages">
  <defs>
    {FONT_STYLE}
    <clipPath id="barClip">
      <rect x="{bx0:.0f}" y="{by0:.0f}" width="{bw:.0f}" height="{bh:.0f}"/>
    </clipPath>
  </defs>
  <g transform="translate({CARD_PAD}, {CARD_PAD})">
  <rect x="0.75" y="0.75" width="{cw - 1.5}" height="{ch - 1.5}" fill="{t['bg_card']}" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="0" y="0" width="48" height="3" fill="{palette[1]}"/>
  <text x="20" y="30" class="mono" font-size="10.5" font-weight="700" letter-spacing="1.1" fill="{t['text_muted']}">TOP LANGUAGES</text>

  <rect x="{bx0:.0f}" y="{by0:.0f}" width="{bw:.0f}" height="{bh:.0f}" fill="{t['bar_bg']}"/>
  <g clip-path="url(#barClip)">
{chr(10).join(bar_rects)}
    <rect x="{bx0 - 60:.0f}" y="{by0:.0f}" width="55" height="{bh:.0f}" fill="#FFFFFF" opacity="0.24">
      <animate attributeName="x" values="{bx0 - 60:.0f};{bx0 + bw + 20:.0f}" dur="3.8s" repeatCount="indefinite"/>
    </rect>
  </g>

{chr(10).join(rows)}
  </g>
</svg>
"""


def main() -> None:
    stats = fetch_graphql_stats()
    if stats is None:
        stats = fetch_public_rest_stats()

    root = Path(__file__).resolve().parent.parent
    assets_dir = root / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    for theme in ("day", "night"):
        (assets_dir / f"stats-streak-{theme}.svg").write_text(build_streak_card(stats, theme), encoding="utf-8")
        (assets_dir / f"stats-flow-{theme}.svg").write_text(build_flow_card(stats, theme), encoding="utf-8")
        (assets_dir / f"stats-langs-{theme}.svg").write_text(build_langs_card(stats, theme), encoding="utf-8")

    print(f"Generated 6 responsive activity SVGs in {assets_dir} (source={stats['source']})")


if __name__ == "__main__":
    main()
