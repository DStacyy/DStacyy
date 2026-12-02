"""Generate adaptive Day & Night UI Card SVGs for DStacyy GitHub README.

Outputs (individual SVGs so GitHub <div align="center"> wraps them responsively):
  - assets/role-{backend,designer,enthusiast,consultant}-{day,night}.svg
  - assets/project-{yao,zai,reichat,scraping}-{day,night}.svg
  - assets/divider-{day,night}.svg
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

THEMES: Dict[str, Dict[str, str]] = {
    "day": {
        "card": "#FFFFFF",
        "card_tint": "#F1F5FA",
        "border": "#D4E0EC",
        "text_main": "#0D1424",
        "text_sub": "#475569",
        "pill_bg": "#0D1424",
        "pill_text": "#FFFFFF",
        "accent_1": "#0D1424",   # Navy signature
        "accent_2": "#0284C7",   # Sky blue
        "accent_3": "#4F46E5",   # Indigo (Rei tone)
        "accent_4": "#CA8A04",   # Warm yellow
        "div_line": "#CBD5E1",
        "div_center": "#0D1424",
    },
    "night": {
        "card": "#111C33",
        "card_tint": "#162340",
        "border": "#223457",
        "text_main": "#F8FAFC",
        "text_sub": "#94A3B8",
        "pill_bg": "#1B2C4D",
        "pill_text": "#E2E8F0",
        "accent_1": "#38BDF8",   # Cyan
        "accent_2": "#FFE600",   # Electric yellow (troubleshooter)
        "accent_3": "#818CF8",   # Rei lavender-blue
        "accent_4": "#34D399",   # Emerald
        "div_line": "#223457",
        "div_center": "#38BDF8",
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


def build_role_card(
    theme_name: str,
    title: str,
    line1: str,
    line2: str,
    accent_key: str,
    icon_template: str,
    pulse_dur: str,
) -> str:
    t = THEMES[theme_name]
    w, h = 210, 124
    acc = t[accent_key]
    icon_markup = icon_template.format(col=acc, card=t["card"])

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{title}">
  <defs>{FONT_STYLE}  </defs>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="12" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="16" y="0.75" width="44" height="3.2" rx="1.6" fill="{acc}"/>
  <rect x="16" y="16" width="32" height="32" rx="8" fill="{t['card_tint']}" stroke="{t['border']}" stroke-width="1"/>
  <g transform="translate(20, 20)">{icon_markup}</g>
  <circle cx="{w - 18}" cy="22" r="3" fill="{acc}" opacity="0.75">
    <animate attributeName="opacity" values="0.3;0.95;0.3" dur="{pulse_dur}" repeatCount="indefinite"/>
  </circle>
  <text x="16" y="72" font-size="14" font-weight="700" fill="{t['text_main']}">{title}</text>
  <text x="16" y="91" font-size="11.5" fill="{t['text_sub']}">{line1}</text>
  <text x="16" y="107" font-size="11.5" fill="{t['text_sub']}">{line2}</text>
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
    w, h = 340, 158
    acc = t[accent_key]

    if visual_kind == "audio":
        anim_icon = f"""    <g transform="translate(282, 20)">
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
        anim_icon = f"""    <g transform="translate(298, 32)">
      <circle cx="0" cy="0" r="14" fill="none" stroke="{acc}" stroke-width="1.5" opacity="0.45">
        <animate attributeName="r" values="11;17;11" dur="2.6s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.65;0.1;0.65" dur="2.6s" repeatCount="indefinite"/>
      </circle>
      <circle cx="0" cy="0" r="12" fill="{t['card_tint']}" stroke="{acc}" stroke-width="1.6"/>
      <polygon points="-3,-5 6,0 -3,5" fill="{acc}"/>
    </g>"""
    elif visual_kind == "chat":
        # Gentle animated 3-dot chat typing indicator
        anim_icon = f"""    <g transform="translate(278, 22)">
      <rect x="0" y="0" width="38" height="22" rx="11" fill="{t['card_tint']}" stroke="{acc}" stroke-width="1.4"/>
      <circle cx="11" cy="11" r="2.2" fill="{acc}">
        <animate attributeName="opacity" values="0.25;1;0.25" dur="1.4s" begin="0s" repeatCount="indefinite"/>
      </circle>
      <circle cx="19" cy="11" r="2.2" fill="{acc}">
        <animate attributeName="opacity" values="0.25;1;0.25" dur="1.4s" begin="0.25s" repeatCount="indefinite"/>
      </circle>
      <circle cx="27" cy="11" r="2.2" fill="{acc}">
        <animate attributeName="opacity" values="0.25;1;0.25" dur="1.4s" begin="0.5s" repeatCount="indefinite"/>
      </circle>
    </g>"""
    else:
        anim_icon = f"""    <g transform="translate(276, 32)">
      <line x1="0" y1="0" x2="38" y2="0" stroke="{t['border']}" stroke-width="2" stroke-linecap="round"/>
      <circle cx="4" cy="0" r="3" fill="{acc}">
        <animate attributeName="cx" values="2;36;2" dur="2.8s" repeatCount="indefinite"/>
      </circle>
      <circle cx="18" cy="0" r="2.2" fill="{acc}" opacity="0.5">
        <animate attributeName="cx" values="18;36;2;18" dur="2.8s" repeatCount="indefinite"/>
      </circle>
    </g>"""

    pills = []
    px = 20.0
    for tag in tags:
        pw = len(tag) * 6.8 + 18.0
        pills.append(
            f'  <rect x="{px:.1f}" y="118" width="{pw:.1f}" height="22" rx="6" fill="{t["pill_bg"]}"/>'
            f'<text x="{px + pw / 2:.1f}" y="133" text-anchor="middle" class="mono" font-size="10.5" font-weight="600" fill="{t["pill_text"]}">{tag}</text>'
        )
        px += pw + 7.0

    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{title} project card">
  <defs>{FONT_STYLE}  </defs>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="14" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="0.75" y="20" width="4" height="44" rx="2" fill="{acc}"/>
  <text x="20" y="31" class="mono" font-size="10" font-weight="700" letter-spacing="1" fill="{acc}">{badge}</text>
  <text x="20" y="55" font-size="20" font-weight="800" fill="{t['text_main']}">{title}</text>
{anim_icon}
  <text x="20" y="81" font-size="12" fill="{t['text_sub']}">{desc1}</text>
  <text x="20" y="98" font-size="12" fill="{t['text_sub']}">{desc2}</text>
{chr(10).join(pills)}
</svg>
"""


def build_divider_svg(theme_name: str) -> str:
    """Clean static horizontal line tapering & fading smoothly to both ends."""
    t = THEMES[theme_name]
    w, h = 900, 10
    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <defs>
    <linearGradient id="taperGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['div_line']}" stop-opacity="0"/>
      <stop offset="18%" stop-color="{t['div_line']}" stop-opacity="0.75"/>
      <stop offset="50%" stop-color="{t['div_center']}" stop-opacity="0.9"/>
      <stop offset="82%" stop-color="{t['div_line']}" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="{t['div_line']}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <path d="M 30,5 Q 450,3.2 870,5 Q 450,6.8 30,5 Z" fill="url(#taperGrad)"/>
</svg>
"""


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    assets = root / "assets"
    assets.mkdir(parents=True, exist_ok=True)

    roles = [
        (
            "backend",
            "Backend Developer",
            "Python logic, automation",
            "&amp; lightweight local tools",
            "accent_1",
            '<path d="M 6,7 L 11,11 L 6,15 M 13,15 L 18,15" fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
            "2.6s",
        ),
        (
            "designer",
            "Graphic Designer",
            "Visual identity, layouts",
            "&amp; clean graphic aesthetics",
            "accent_3",
            '<path d="M 12,4 L 14.2,9.8 L 20,12 L 14.2,14.2 L 12,20 L 9.8,14.2 L 4,12 L 9.8,9.8 Z" fill="none" stroke="{col}" stroke-width="1.8" stroke-linejoin="round"/>',
            "3.1s",
        ),
        (
            "enthusiast",
            "Tech Enthusiast",
            "Always exploring hardware,",
            "software &amp; modern workflows",
            "accent_2",
            '<rect x="7" y="7" width="10" height="10" rx="2" fill="none" stroke="{col}" stroke-width="1.8"/><path d="M 10,4 V 7 M 14,4 V 7 M 10,17 V 20 M 14,17 V 20 M 4,10 H 7 M 4,14 H 7 M 17,10 H 20 M 17,14 H 20" stroke="{col}" stroke-width="1.6" stroke-linecap="round"/>',
            "3.6s",
        ),
        (
            "consultant",
            "Device Consultant",
            "Helping peers pick the right",
            "mice, keyboards &amp; laptops",
            "accent_4",
            '<path d="M 5,8 H 19 M 5,16 H 19" stroke="{col}" stroke-width="1.8" stroke-linecap="round"/><circle cx="10" cy="8" r="2.3" fill="{card}" stroke="{col}" stroke-width="1.8"/><circle cx="15" cy="16" r="2.3" fill="{card}" stroke="{col}" stroke-width="1.8"/>',
            "4.1s",
        ),
    ]

    projects = [
        (
            "yao",
            "Yao",
            "DESKTOP AUDIO",
            "Lightweight local MP3 audio player",
            "built for smooth offline listening.",
            ["Tauri 2", "Rust", "React"],
            "accent_1",
            "audio",
        ),
        (
            "zai",
            "Zai",
            "DESKTOP VIDEO",
            "Clean local MP4 video player with",
            "fast playback &amp; minimal footprint.",
            ["Tauri 2", "Rust", "React"],
            "accent_2",
            "video",
        ),
        (
            "reichat",
            "Rei Chat",
            "IN PROGRESS · DESKTOP APP",
            "Interactive Rei Ayanami companion",
            "with live 2D rig &amp; ambient audio.",
            ["Python", "pywebview", "Canvas 2D"],
            "accent_3",
            "chat",
        ),
        (
            "scraping",
            "Data Scraping",
            "INTERNSHIP · AUTOMATION",
            "Automated web data extraction &amp;",
            "cleaning pipelines in Python.",
            ["Python", "BS4", "Pandas"],
            "accent_4",
            "data",
        ),
    ]

    for theme in ("day", "night"):
        (assets / f"divider-{theme}.svg").write_text(build_divider_svg(theme), encoding="utf-8")

        for slug, title, l1, l2, acc, icon, dur in roles:
            (assets / f"role-{slug}-{theme}.svg").write_text(
                build_role_card(theme, title, l1, l2, acc, icon, dur),
                encoding="utf-8",
            )

        for slug, title, badge, d1, d2, tags, acc, vkind in projects:
            (assets / f"project-{slug}-{theme}.svg").write_text(
                build_project_card(theme, title, badge, d1, d2, tags, acc, vkind),
                encoding="utf-8",
            )

    print("Generated all responsive Day & Night UI Card SVGs in assets/")


if __name__ == "__main__":
    main()
