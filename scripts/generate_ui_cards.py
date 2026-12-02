"""Generate adaptive Day & Night UI Card SVGs for DStacyy GitHub README.

Outputs:
  - assets/roles-day.svg / assets/roles-night.svg
  - assets/project-yao-day.svg / assets/project-yao-night.svg
  - assets/project-zai-day.svg / assets/project-zai-night.svg
  - assets/project-scraping-day.svg / assets/project-scraping-night.svg
  - assets/divider-day.svg / assets/divider-night.svg
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

THEMES: Dict[str, Dict[str, str]] = {
    "day": {
        "bg": "#F8FAFC",
        "card": "#FFFFFF",
        "card_tint": "#F1F5FA",
        "border": "#D4E0EC",
        "text_main": "#0D1424",
        "text_sub": "#475569",
        "text_muted": "#64748B",
        "pill_bg": "#0D1424",
        "pill_text": "#FFFFFF",
        "accent_1": "#0D1424",   # Navy signature
        "accent_2": "#0284C7",   # Sky blue
        "accent_3": "#4F46E5",   # Indigo (Rei tone)
        "accent_4": "#CA8A04",   # Warm yellow
        "div_line": "#D4E0EC",
        "div_glow": "#0D1424",
    },
    "night": {
        "bg": "#0D1424",
        "card": "#111C33",
        "card_tint": "#162340",
        "border": "#223457",
        "text_main": "#F8FAFC",
        "text_sub": "#94A3B8",
        "text_muted": "#64748B",
        "pill_bg": "#1B2C4D",
        "pill_text": "#E2E8F0",
        "accent_1": "#38BDF8",   # Cyan
        "accent_2": "#FFE600",   # Electric yellow (troubleshooter)
        "accent_3": "#818CF8",   # Rei lavender-blue
        "accent_4": "#34D399",   # Emerald
        "div_line": "#1E3052",
        "div_glow": "#38BDF8",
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


def build_roles_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 900, 128

    roles = [
        {
            "title": "Backend Developer",
            "line1": "Python logic, automation",
            "line2": "&amp; lightweight local tools",
            "accent": t["accent_1"],
            # Terminal >_ icon
            "icon": '<path d="M 6,7 L 11,11 L 6,15 M 13,15 L 18,15" fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
        },
        {
            "title": "Graphic Designer",
            "line1": "Visual identity, layouts",
            "line2": "&amp; clean graphic aesthetics",
            "accent": t["accent_3"],
            # Pen nib / sparkle icon
            "icon": '<path d="M 12,4 L 14.2,9.8 L 20,12 L 14.2,14.2 L 12,20 L 9.8,14.2 L 4,12 L 9.8,9.8 Z" fill="none" stroke="{col}" stroke-width="1.8" stroke-linejoin="round"/>',
        },
        {
            "title": "Tech Enthusiast",
            "line1": "Always exploring hardware,",
            "line2": "software &amp; modern workflows",
            "accent": t["accent_2"],
            # CPU / chip icon
            "icon": '<rect x="7" y="7" width="10" height="10" rx="2" fill="none" stroke="{col}" stroke-width="1.8"/><path d="M 10,4 V 7 M 14,4 V 7 M 10,17 V 20 M 14,17 V 20 M 4,10 H 7 M 4,14 H 7 M 17,10 H 20 M 17,14 H 20" stroke="{col}" stroke-width="1.6" stroke-linecap="round"/>',
        },
        {
            "title": "Device Consultant",
            "line1": "Helping peers pick the right",
            "line2": "mice, keyboards &amp; laptops",
            "accent": t["accent_4"],
            # Sliders / gear tune icon
            "icon": '<path d="M 5,8 H 19 M 5,16 H 19" stroke="{col}" stroke-width="1.8" stroke-linecap="round"/><circle cx="10" cy="8" r="2.3" fill="{card}" stroke="{col}" stroke-width="1.8"/><circle cx="15" cy="16" r="2.3" fill="{card}" stroke="{col}" stroke-width="1.8"/>',
        },
    ]

    cards_svg: List[str] = []
    gap = 14
    card_w = (w - gap * 3) / 4.0  # 214.5
    for idx, r in enumerate(roles):
        x = idx * (card_w + gap)
        acc = r["accent"]
        icon_markup = r["icon"].format(col=acc, card=t["card"])
        cards_svg.append(f"""  <g transform="translate({x:.1f}, 0)">
    <rect x="0.75" y="0.75" width="{card_w - 1.5:.1f}" height="{h - 1.5}" rx="12" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.5"/>
    <!-- Colored top accent bar -->
    <rect x="16" y="0.75" width="46" height="3.2" rx="1.6" fill="{acc}"/>
    <!-- Icon badge -->
    <rect x="16" y="18" width="32" height="32" rx="8" fill="{t['card_tint']}" stroke="{t['border']}" stroke-width="1"/>
    <g transform="translate(20, 22)">{icon_markup}</g>
    <!-- Subtle pulsing dot -->
    <circle cx="{card_w - 20:.1f}" cy="24" r="3" fill="{acc}" opacity="0.75">
      <animate attributeName="opacity" values="0.3;0.95;0.3" dur="{2.6 + idx * 0.5:.1f}s" repeatCount="indefinite"/>
    </circle>
    <!-- Title & description -->
    <text x="16" y="74" font-size="14" font-weight="700" fill="{t['text_main']}">{r['title']}</text>
    <text x="16" y="94" font-size="11.5" fill="{t['text_sub']}">{r['line1']}</text>
    <text x="16" y="110" font-size="11.5" fill="{t['text_sub']}">{r['line2']}</text>
  </g>""")

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Roles and Beyond Code">
  <defs>{FONT_STYLE}  </defs>
{chr(10).join(cards_svg)}
</svg>
"""


def build_project_card(
    theme_name: str,
    title: str,
    badge: str,
    desc1: str,
    desc2: str,
    tags: List[str],
    accent_key: str,
    visual_kind: str,
) -> str:
    t = THEMES[theme_name]
    w, h = 290, 162
    acc = t[accent_key]

    if visual_kind == "audio":
        # Animated mini equalizer bars
        anim_icon = f"""    <g transform="translate(232, 20)">
      <rect x="0" y="10" width="4" height="14" rx="2" fill="{acc}">
        <animate attributeName="height" values="6;18;8;14;6" dur="1.6s" repeatCount="indefinite"/>
        <animate attributeName="y" values="18;6;16;10;18" dur="1.6s" repeatCount="indefinite"/>
      </rect>
      <rect x="8" y="6" width="4" height="18" rx="2" fill="{acc}">
        <animate attributeName="height" values="16;7;19;9;16" dur="1.3s" repeatCount="indefinite"/>
        <animate attributeName="y" values="8;17;5;15;8" dur="1.3s" repeatCount="indefinite"/>
      </rect>
      <rect x="16" y="12" width="4" height="12" rx="2" fill="{acc}">
        <animate attributeName="height" values="9;17;6;15;9" dur="1.8s" repeatCount="indefinite"/>
        <animate attributeName="y" values="15;7;18;9;15" dur="1.8s" repeatCount="indefinite"/>
      </rect>
      <rect x="24" y="8" width="4" height="16" rx="2" fill="{acc}">
        <animate attributeName="height" values="14;6;16;8;14" dur="1.45s" repeatCount="indefinite"/>
        <animate attributeName="y" values="10;18;8;16;10" dur="1.45s" repeatCount="indefinite"/>
      </rect>
    </g>"""
    elif visual_kind == "video":
        # Play icon with gentle pulse ring
        anim_icon = f"""    <g transform="translate(248, 32)">
      <circle cx="0" cy="0" r="14" fill="none" stroke="{acc}" stroke-width="1.5" opacity="0.45">
        <animate attributeName="r" values="11;17;11" dur="2.6s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.65;0.1;0.65" dur="2.6s" repeatCount="indefinite"/>
      </circle>
      <circle cx="0" cy="0" r="12" fill="{t['card_tint']}" stroke="{acc}" stroke-width="1.6"/>
      <polygon points="-3,-5 6,0 -3,5" fill="{acc}"/>
    </g>"""
    else:
        # Data scraping flowing dots
        anim_icon = f"""    <g transform="translate(226, 32)">
      <line x1="0" y1="0" x2="36" y2="0" stroke="{t['border']}" stroke-width="2" stroke-linecap="round"/>
      <circle cx="4" cy="0" r="3" fill="{acc}">
        <animate attributeName="cx" values="2;34;2" dur="2.8s" repeatCount="indefinite"/>
      </circle>
      <circle cx="18" cy="0" r="2.2" fill="{acc}" opacity="0.5">
        <animate attributeName="cx" values="18;34;2;18" dur="2.8s" repeatCount="indefinite"/>
      </circle>
    </g>"""

    # Tag pills along bottom
    pills = []
    px = 20.0
    for tag in tags:
        pw = len(tag) * 6.8 + 18.0
        pills.append(
            f'  <rect x="{px:.1f}" y="122" width="{pw:.1f}" height="22" rx="6" fill="{t["pill_bg"]}"/>'
            f'<text x="{px + pw / 2:.1f}" y="137" text-anchor="middle" class="mono" font-size="10.5" font-weight="600" fill="{t["pill_text"]}">{tag}</text>'
        )
        px += pw + 7.0

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{title} project card">
  <defs>{FONT_STYLE}  </defs>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="14" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.5"/>
  <!-- Left vertical color accent bar -->
  <rect x="0.75" y="20" width="4" height="44" rx="2" fill="{acc}"/>

  <!-- Category label -->
  <text x="20" y="31" class="mono" font-size="10" font-weight="700" letter-spacing="1" fill="{acc}">{badge}</text>
  <!-- Project title -->
  <text x="20" y="56" font-size="20" font-weight="800" fill="{t['text_main']}">{title}</text>

  <!-- Animated micro-icon -->
{anim_icon}

  <!-- Description -->
  <text x="20" y="83" font-size="12" fill="{t['text_sub']}">{desc1}</text>
  <text x="20" y="100" font-size="12" fill="{t['text_sub']}">{desc2}</text>

  <!-- Stack tags -->
{chr(10).join(pills)}
</svg>
"""


def build_divider_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 900, 14
    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <defs>
    <linearGradient id="divGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['div_line']}" stop-opacity="0"/>
      <stop offset="20%" stop-color="{t['div_line']}" stop-opacity="1"/>
      <stop offset="50%" stop-color="{t['div_glow']}" stop-opacity="0.9"/>
      <stop offset="80%" stop-color="{t['div_line']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['div_line']}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="0" y="6" width="{w}" height="2" rx="1" fill="url(#divGrad)"/>
  <circle cx="0" cy="7" r="3" fill="{t['div_glow']}" opacity="0.85">
    <animate attributeName="cx" values="90;810;90" dur="6.5s" repeatCount="indefinite" calcMode="spline" keyTimes="0;0.5;1" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>
  </circle>
</svg>
"""


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    assets = root / "assets"
    assets.mkdir(parents=True, exist_ok=True)

    for theme in ("day", "night"):
        (assets / f"roles-{theme}.svg").write_text(build_roles_svg(theme), encoding="utf-8")
        (assets / f"divider-{theme}.svg").write_text(build_divider_svg(theme), encoding="utf-8")

        (assets / f"project-yao-{theme}.svg").write_text(
            build_project_card(
                theme,
                title="Yao",
                badge="DESKTOP AUDIO",
                desc1="Lightweight local MP3 player built",
                desc2="for smooth offline listening.",
                tags=["pywebview", "Tauri", "Audio"],
                accent_key="accent_1",
                visual_kind="audio",
            ),
            encoding="utf-8",
        )
        (assets / f"project-zai-{theme}.svg").write_text(
            build_project_card(
                theme,
                title="Zai",
                badge="DESKTOP VIDEO",
                desc1="Clean local MP4 video player with",
                desc2="fast playback &amp; minimal footprint.",
                tags=["pywebview", "Tauri", "Video"],
                accent_key="accent_2",
                visual_kind="video",
            ),
            encoding="utf-8",
        )
        (assets / f"project-scraping-{theme}.svg").write_text(
            build_project_card(
                theme,
                title="Data Scraping",
                badge="INTERNSHIP · AUTOMATION",
                desc1="Automated web data extraction &amp;",
                desc2="cleaning pipelines in Python.",
                tags=["Python", "BS4", "Pandas"],
                accent_key="accent_3",
                visual_kind="data",
            ),
            encoding="utf-8",
        )

    print("Generated all Day & Night UI Card SVGs in assets/")


if __name__ == "__main__":
    main()
