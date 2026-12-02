"""Generate Day and Night paint-on-glass stop-motion hero SVGs for GitHub README.

Outputs:
  - assets/troubleshooter-day.svg
  - assets/troubleshooter-night.svg

Features:
  - 4 distinct camera-angle clips in a 12s seamless loop
  - Deliberate low-FPS stop-motion cadence using SMIL calcMode="discrete"
  - 3 hand-painted micro-frames per clip (snowfall, wind, scarf/fabric & brush boil)
  - Paint-on-glass painterly brushwork, layered strokes, and subtle glass texture
  - Identical composition across Day and Night palettes for <picture> theme switching
"""

from __future__ import annotations

import math
import os
import random
from pathlib import Path
from typing import Dict, List, Tuple

W, H = 900, 320
TOTAL_DUR = 12.0  # seconds

# Clip timing windows (start, end) in seconds
CLIPS = [
    ("clip1", 0.0, 2.8),   # Wide shot: hunter at snowy cliff edge with rifle bag
    ("clip2", 2.8, 5.4),   # Medium close-up: upper body, camo, shemagh, goggles
    ("clip3", 5.4, 7.6),   # Extreme close-up: face & dark goggles reflecting landscape
    ("clip4", 7.6, 12.0),  # High-angle back view: valley of snowy pines + "the trouble-shooter"
]

THEMES: Dict[str, Dict[str, str]] = {
    "day": {
        "sky_top": "#8EB1CE",
        "sky_mid": "#BDD4E6",
        "sky_bot": "#EAF2F8",
        "sky_stroke1": "#A6C4DC",
        "sky_stroke2": "#D8E7F3",
        "sky_stroke3": "#FFFFFF",
        "celestial": "#FFFDF2",
        "celestial_glow": "#FFFFFF",
        "far_mtn": "#9DB6CC",
        "mid_mtn": "#7E9BB5",
        "near_mtn": "#6785A0",
        "valley_base": "#C9DAE8",
        "valley_mist": "#E8F1F8",
        "snow_bright": "#F7FAFD",
        "snow_mid": "#D8E5F0",
        "snow_shadow": "#8BA4BC",
        "snow_deep": "#566F88",
        "cliff_rock": "#4A5C6E",
        "cliff_dark": "#2E3C4B",
        "pine_dark": "#3A525C",
        "pine_mid": "#57717D",
        "pine_snow": "#F2F7FB",
        "parka_light": "#EFF4F8",
        "parka_mid": "#CBD7E2",
        "parka_shadow": "#879BAE",
        "parka_dark": "#56697C",
        "camo_1": "#A5B5C4",
        "camo_2": "#74889B",
        "camo_3": "#DCE5ED",
        "balaclava": "#F4F7FA",
        "balaclava_sh": "#B9C8D6",
        "scarf_base": "#C5D0DA",
        "scarf_dark": "#2C3540",
        "goggle_frame": "#1B222A",
        "goggle_lens1": "#111A24",
        "goggle_lens2": "#2E4860",
        "goggle_glint": "#E8F4FF",
        "headset": "#2A323B",
        "bag_base": "#3B4652",
        "bag_light": "#5B6A7A",
        "bag_dark": "#1E262E",
        "strap": "#252D36",
        "snow_flake": "#FFFFFF",
        "snow_flake_alt": "#D9E8F5",
        "frame_border": "#B8CCE0",
        "vignette": "#3A546E",
        "text_yellow": "#FFE600",
        "text_yellow_hi": "#FFF46B",
        "text_outline": "#1C2733",
        "text_shadow": "#101922",
        "rim_light": "#FFFFFF",
    },
    "night": {
        "sky_top": "#060C18",
        "sky_mid": "#0E1D34",
        "sky_bot": "#1C3554",
        "sky_stroke1": "#122642",
        "sky_stroke2": "#1F3C61",
        "sky_stroke3": "#355C87",
        "celestial": "#E4F1FF",
        "celestial_glow": "#6BA3D6",
        "far_mtn": "#162A44",
        "mid_mtn": "#102138",
        "near_mtn": "#0B182A",
        "valley_base": "#14263D",
        "valley_mist": "#26466B",
        "snow_bright": "#9FC0DE",
        "snow_mid": "#5D82A6",
        "snow_shadow": "#2A4463",
        "snow_deep": "#122236",
        "cliff_rock": "#162436",
        "cliff_dark": "#09111C",
        "pine_dark": "#0B1824",
        "pine_mid": "#172D40",
        "pine_snow": "#8BB0D1",
        "parka_light": "#8EACC7",
        "parka_mid": "#53718E",
        "parka_shadow": "#293F57",
        "parka_dark": "#132131",
        "camo_1": "#3E5975",
        "camo_2": "#1F3349",
        "camo_3": "#7496B5",
        "balaclava": "#9AB6D0",
        "balaclava_sh": "#496582",
        "scarf_base": "#4E667D",
        "scarf_dark": "#0E151E",
        "goggle_frame": "#090E14",
        "goggle_lens1": "#050B12",
        "goggle_lens2": "#1A3D5E",
        "goggle_glint": "#8FD0FF",
        "headset": "#131B24",
        "bag_base": "#1A2430",
        "bag_light": "#314459",
        "bag_dark": "#0A1017",
        "strap": "#0E151D",
        "snow_flake": "#CFE7FF",
        "snow_flake_alt": "#7BA4CC",
        "frame_border": "#26415E",
        "vignette": "#03070F",
        "text_yellow": "#FFE600",
        "text_yellow_hi": "#FFF57A",
        "text_outline": "#070E17",
        "text_shadow": "#02050A",
        "rim_light": "#A6D4FF",
    },
}


def fmt(n: float) -> str:
    return f"{n:.1f}"


def brush_ribbon(
    points: List[Tuple[float, float]],
    width: float,
    color: str,
    opacity: float = 0.85,
    jitter: float = 0.0,
    rng: random.Random | None = None,
) -> str:
    """Create a tapered painterly brush stroke path along a polyline."""
    if rng is None:
        rng = random.Random(1)
    pts = [
        (x + rng.uniform(-jitter, jitter), y + rng.uniform(-jitter, jitter))
        for x, y in points
    ]
    d = f"M {fmt(pts[0][0])},{fmt(pts[0][1])}"
    if len(pts) == 2:
        mx = (pts[0][0] + pts[1][0]) / 2 + rng.uniform(-2, 2)
        my = (pts[0][1] + pts[1][1]) / 2 + rng.uniform(-2, 2)
        d += f" Q {fmt(mx)},{fmt(my)} {fmt(pts[1][0])},{fmt(pts[1][1])}"
    else:
        for i in range(1, len(pts) - 1):
            xc = (pts[i][0] + pts[i + 1][0]) / 2
            yc = (pts[i][1] + pts[i + 1][1]) / 2
            d += f" Q {fmt(pts[i][0])},{fmt(pts[i][1])} {fmt(xc)},{fmt(yc)}"
        d += f" L {fmt(pts[-1][0])},{fmt(pts[-1][1])}"
    return (
        f'<path d="{d}" fill="none" stroke="{color}" '
        f'stroke-width="{fmt(width)}" stroke-linecap="round" '
        f'stroke-linejoin="round" opacity="{opacity:.2f}"/>'
    )


def discrete_clip_anim(t_start: float, t_end: float) -> str:
    """SMIL discrete visibility animation for a clip window."""
    s = t_start / TOTAL_DUR
    e = t_end / TOTAL_DUR
    if t_start == 0.0:
        kt = f"0;{e:.4f};1"
        vals = "1;0;0"
    elif t_end >= TOTAL_DUR:
        kt = f"0;{s:.4f};1"
        vals = "0;1;1"
    else:
        kt = f"0;{s:.4f};{e:.4f};1"
        vals = "0;1;0;0"
    return (
        f'<animate attributeName="opacity" values="{vals}" '
        f'keyTimes="{kt}" dur="{TOTAL_DUR:.1f}s" calcMode="discrete" '
        f'repeatCount="indefinite"/>'
    )


def discrete_microframe_anim(t_start: float, t_end: float, frame_idx: int, n_frames: int = 3, step: float = 0.36) -> str:
    """SMIL discrete opacity animation cycling micro-frames (0,1,2) inside a clip window.

    Produces an authentic ~2.8 FPS stop-motion feel with hard frame cuts.
    """
    times = [0.0]
    vals = [0]
    t = t_start
    idx = 0
    while t < t_end - 0.01:
        active = 1 if (idx % n_frames == frame_idx) else 0
        kt = t / TOTAL_DUR
        if kt > times[-1] + 0.0001:
            times.append(kt)
            vals.append(active)
        else:
            vals[-1] = active
        t += step
        idx += 1
    end_kt = t_end / TOTAL_DUR
    if end_kt < 1.0:
        times.append(end_kt)
        vals.append(0)
    if times[-1] < 1.0:
        times.append(1.0)
        vals.append(vals[-1])
    kt_str = ";".join(f"{x:.4f}" for x in times)
    v_str = ";".join(str(v) for v in vals)
    return (
        f'<animate attributeName="opacity" values="{v_str}" '
        f'keyTimes="{kt_str}" dur="{TOTAL_DUR:.1f}s" calcMode="discrete" '
        f'repeatCount="indefinite"/>'
    )


def painterly_sky(c: Dict[str, str], rng: random.Random, moon_pos: Tuple[float, float], is_night: bool) -> str:
    parts = [f'<rect width="{W}" height="{H}" fill="url(#skyGrad)"/>']
    # Wide painterly sky brush sweeps
    for _ in range(26):
        y = rng.uniform(5, 220)
        x1 = rng.uniform(-60, W - 120)
        length = rng.uniform(140, 380)
        col = rng.choice([c["sky_stroke1"], c["sky_stroke2"], c["sky_stroke3"]])
        w = rng.uniform(10, 34)
        op = rng.uniform(0.14, 0.34)
        parts.append(
            brush_ribbon(
                [(x1, y), (x1 + length * 0.5, y + rng.uniform(-10, 10)), (x1 + length, y + rng.uniform(-8, 8))],
                width=w,
                color=col,
                opacity=op,
                rng=rng,
            )
        )
    # Soft backlit sun/moon glow behind the painted glass
    mx, my = moon_pos
    parts.append(f'<circle cx="{fmt(mx)}" cy="{fmt(my)}" r="95" fill="url(#celestialGlow)" opacity="0.65"/>')
    if is_night:
        parts.append(f'<circle cx="{fmt(mx)}" cy="{fmt(my)}" r="22" fill="{c["celestial"]}" opacity="0.88" filter="url(#paintSoft)"/>')
        # Subtle painted stars
        for _ in range(28):
            sx = rng.uniform(20, W - 20)
            sy = rng.uniform(12, 130)
            sr = rng.uniform(0.8, 1.9)
            parts.append(f'<circle cx="{fmt(sx)}" cy="{fmt(sy)}" r="{fmt(sr)}" fill="#DCEEFF" opacity="{rng.uniform(0.35, 0.85):.2f}"/>')
    else:
        parts.append(f'<circle cx="{fmt(mx)}" cy="{fmt(my)}" r="34" fill="{c["celestial"]}" opacity="0.55" filter="url(#paintSoft)"/>')
    return "\n".join(parts)


def pine_tree(
    x: float,
    y_base: float,
    scale: float,
    c: Dict[str, str],
    rng: random.Random,
    snow_heavy: float = 0.85,
) -> str:
    """Paint-on-glass style snow-laden pine tree made of layered brush dabs."""
    parts = []
    h = 72 * scale
    w_base = 28 * scale
    # Trunk dab
    parts.append(
        f'<line x1="{fmt(x)}" y1="{fmt(y_base)}" x2="{fmt(x + rng.uniform(-1.5, 1.5))}" '
        f'y2="{fmt(y_base - h * 0.85)}" stroke="{c["pine_dark"]}" stroke-width="{fmt(max(1.5, 3.2 * scale))}" '
        f'stroke-linecap="round" opacity="0.9"/>'
    )
    tiers = 6
    for i in range(tiers):
        frac = i / (tiers - 1)
        ty = y_base - h * (0.15 + 0.82 * frac)
        tw = w_base * (1.0 - 0.78 * frac) * rng.uniform(0.88, 1.12)
        # Dark pine bough strokes
        parts.append(
            f'<path d="M {fmt(x)},{fmt(ty - 7 * scale)} '
            f'Q {fmt(x - tw * 0.6)},{fmt(ty + 1 * scale)} {fmt(x - tw)},{fmt(ty + 6 * scale)} '
            f'Q {fmt(x)},{fmt(ty + 2 * scale)} {fmt(x + tw)},{fmt(ty + 6 * scale)} '
            f'Q {fmt(x + tw * 0.6)},{fmt(ty + 1 * scale)} {fmt(x)},{fmt(ty - 7 * scale)} Z" '
            f'fill="{c["pine_dark"] if i % 2 == 0 else c["pine_mid"]}" opacity="0.92"/>'
        )
        # Thick white snow clump on top of each bough
        sw = tw * snow_heavy
        parts.append(
            f'<path d="M {fmt(x)},{fmt(ty - 8 * scale)} '
            f'Q {fmt(x - sw * 0.55)},{fmt(ty - 2 * scale)} {fmt(x - sw)},{fmt(ty + 2 * scale)} '
            f'Q {fmt(x)},{fmt(ty - 2 * scale)} {fmt(x + sw)},{fmt(ty + 2 * scale)} '
            f'Q {fmt(x + sw * 0.55)},{fmt(ty - 2 * scale)} {fmt(x)},{fmt(ty - 8 * scale)} Z" '
            f'fill="{c["pine_snow"]}" opacity="{rng.uniform(0.78, 0.96):.2f}"/>'
        )
    return "\n".join(parts)


def snow_microframe(
    c: Dict[str, str],
    seed: int,
    count: int = 42,
    wind_dx: float = 28.0,
    wind_dy: float = 10.0,
    streak_count: int = 9,
) -> str:
    """Falling snow & painterly wind streaks for a single low-FPS micro-frame."""
    rng = random.Random(seed)
    parts = []
    for _ in range(streak_count):
        sx = rng.uniform(-30, W)
        sy = rng.uniform(15, H - 15)
        length = rng.uniform(55, 165)
        parts.append(
            brush_ribbon(
                [(sx, sy), (sx + length, sy + wind_dy * rng.uniform(0.4, 1.3))],
                width=rng.uniform(1.4, 3.6),
                color=c["snow_flake"],
                opacity=rng.uniform(0.14, 0.34),
                rng=rng,
            )
        )
    for _ in range(count):
        fx = rng.uniform(8, W - 8)
        fy = rng.uniform(8, H - 8)
        r = rng.uniform(1.2, 3.8)
        col = c["snow_flake"] if rng.random() > 0.3 else c["snow_flake_alt"]
        op = rng.uniform(0.45, 0.92)
        if r > 2.7:
            # Soft painterly flake dab
            parts.append(
                f'<ellipse cx="{fmt(fx)}" cy="{fmt(fy)}" rx="{fmt(r * 1.25)}" ry="{fmt(r * 0.85)}" '
                f'transform="rotate({rng.randint(-25, 25)} {fmt(fx)} {fmt(fy)})" '
                f'fill="{col}" opacity="{op:.2f}"/>'
            )
        else:
            parts.append(f'<circle cx="{fmt(fx)}" cy="{fmt(fy)}" r="{fmt(r)}" fill="{col}" opacity="{op:.2f}"/>')
    return "\n".join(parts)


def camo_patches(
    bounds: Tuple[float, float, float, float],
    c: Dict[str, str],
    rng: random.Random,
    count: int = 16,
    scale: float = 1.0,
) -> str:
    """Painterly snow-camo brush blotches."""
    x0, y0, x1, y1 = bounds
    parts = []
    for _ in range(count):
        cx = rng.uniform(x0, x1)
        cy = rng.uniform(y0, y1)
        rx = rng.uniform(6, 18) * scale
        ry = rng.uniform(4, 10) * scale
        ang = rng.uniform(-40, 40)
        col = rng.choice([c["camo_1"], c["camo_2"], c["camo_3"]])
        op = rng.uniform(0.42, 0.78)
        parts.append(
            f'<ellipse cx="{fmt(cx)}" cy="{fmt(cy)}" rx="{fmt(rx)}" ry="{fmt(ry)}" '
            f'transform="rotate({fmt(ang)} {fmt(cx)} {fmt(cy)})" fill="{col}" opacity="{op:.2f}"/>'
        )
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# CLIP 1: Wide Shot — Hunter at snowy cliff edge with long rifle bag on back
# ---------------------------------------------------------------------------
def build_clip1(c: Dict[str, str], is_night: bool) -> str:
    rng = random.Random(101)
    parts = []
    parts.append(painterly_sky(c, rng, (690, 72), is_night))

    # Distant snowy mountain peaks
    parts.append(
        f'<path d="M 0,185 L 120,128 L 240,160 L 385,108 L 510,152 L 645,96 L 775,140 L 900,112 L 900,320 L 0,320 Z" '
        f'fill="{c["far_mtn"]}" opacity="0.88" filter="url(#paint)"/>'
    )
    parts.append(
        f'<path d="M 0,215 L 180,168 L 320,198 L 480,148 L 620,192 L 790,155 L 900,185 L 900,320 L 0,320 Z" '
        f'fill="{c["mid_mtn"]}" opacity="0.85" filter="url(#paint)"/>'
    )
    # Mist & valley snow basin
    parts.append(
        f'<path d="M 260,210 Q 540,188 900,222 L 900,320 L 260,320 Z" '
        f'fill="{c["valley_base"]}" opacity="0.92" filter="url(#paintSoft)"/>'
    )

    # Valley pine forest (right half, far below cliff)
    pine_rng = random.Random(102)
    for px, py, sc in [
        (430, 265, 0.55), (470, 275, 0.62), (515, 258, 0.50), (555, 282, 0.72),
        (605, 268, 0.58), (648, 290, 0.80), (700, 274, 0.65), (748, 296, 0.86),
        (798, 278, 0.70), (845, 302, 0.92), (882, 284, 0.68),
    ]:
        parts.append(pine_tree(px, py, sc, c, pine_rng))

    # Foreground snowy cliff ledge on left-center
    parts.append(
        f'<path d="M -10,232 Q 110,222 230,228 Q 340,235 412,248 L 455,320 L -10,320 Z" '
        f'fill="{c["cliff_rock"]}" filter="url(#paint)"/>'
    )
    # Craggy cliff edge rock strokes
    parts.append(
        f'<path d="M 350,248 L 408,248 L 448,320 L 320,320 Q 345,280 350,248 Z" '
        f'fill="{c["cliff_dark"]}" opacity="0.82" filter="url(#paint)"/>'
    )
    # Thick snow blanket draped over cliff top
    parts.append(
        f'<path d="M -10,228 Q 95,212 215,218 Q 320,224 416,246 Q 385,264 335,256 '
        f'Q 240,268 140,258 Q 55,268 -10,256 Z" fill="{c["snow_bright"]}" filter="url(#paint)"/>'
    )
    parts.append(
        brush_ribbon([(15, 240), (140, 232), (275, 238), (390, 248)], 12, c["snow_mid"], 0.65, rng=rng)
    )
    parts.append(
        brush_ribbon([(190, 250), (295, 252), (370, 258)], 8, c["snow_shadow"], 0.6, rng=rng)
    )

    # Hunter shadow on snow
    parts.append(
        f'<ellipse cx="268" cy="242" rx="52" ry="9" fill="{c["snow_deep"]}" opacity="0.45" filter="url(#paintSoft)"/>'
    )

    # --- HUNTER FULL FIGURE (standing at cliff edge, x~260) ---
    parts.append('<g filter="url(#paint)">')
    # Long rifle bag slung diagonally across back (top-left above shoulder to lower-right hip)
    parts.append(
        f'<path d="M 218,86 L 234,82 L 298,184 L 278,194 Z" fill="{c["bag_base"]}"/>'
    )
    parts.append(
        f'<path d="M 222,86 L 230,84 L 290,183 L 283,187 Z" fill="{c["bag_light"]}" opacity="0.7"/>'
    )
    # Muzzle cap / pouch detail on rifle bag
    parts.append(f'<rect x="215" y="79" width="21" height="10" rx="3" transform="rotate(-14 225 84)" fill="{c["bag_dark"]}"/>')
    parts.append(f'<line x1="234" y1="108" x2="250" y2="100" stroke="{c["bag_dark"]}" stroke-width="3"/>')
    parts.append(f'<line x1="258" y1="146" x2="274" y2="138" stroke="{c["bag_dark"]}" stroke-width="3"/>')

    # Legs / winter camo trousers & boots
    parts.append(
        f'<path d="M 238,182 L 258,182 L 254,234 L 232,235 Z" fill="{c["parka_mid"]}"/>'
    )
    parts.append(
        f'<path d="M 262,182 L 284,182 L 292,235 L 269,235 Z" fill="{c["parka_shadow"]}"/>'
    )
    # Boots
    parts.append(f'<path d="M 230,230 L 256,230 L 260,242 L 226,242 Z" fill="{c["bag_dark"]}"/>')
    parts.append(f'<path d="M 268,230 L 293,230 L 302,242 L 266,242 Z" fill="{c["bag_dark"]}"/>')

    # Winter parka torso (snow camo)
    parts.append(
        f'<path d="M 230,114 Q 260,104 290,116 L 298,186 Q 262,194 226,185 Z" fill="{c["parka_light"]}"/>'
    )
    # Parka shadows & folds
    parts.append(
        f'<path d="M 262,114 L 290,116 L 298,186 L 268,188 Z" fill="{c["parka_mid"]}" opacity="0.65"/>'
    )
    # Arms
    parts.append(
        f'<path d="M 232,118 Q 214,142 222,175 L 236,174 Q 232,148 242,126 Z" fill="{c["parka_mid"]}"/>'
    )
    parts.append(
        f'<path d="M 284,120 Q 304,144 295,176 L 281,175 Q 286,150 278,128 Z" fill="{c["parka_shadow"]}"/>'
    )
    # Tactical gloves
    parts.append(f'<circle cx="229" cy="177" r="6" fill="{c["bag_dark"]}"/>')
    parts.append(f'<circle cx="288" cy="177" r="6" fill="{c["bag_dark"]}"/>')
    # Camo blotches on parka
    parts.append(camo_patches((230, 120, 292, 184), c, random.Random(103), count=14, scale=0.55))
    # Chest tactical rig & diagonal rifle-bag strap
    parts.append(f'<path d="M 235,114 L 286,172" stroke="{c["strap"]}" stroke-width="5.5" stroke-linecap="round"/>')
    parts.append(f'<rect x="233" y="158" width="56" height="10" rx="2" fill="{c["strap"]}" opacity="0.85"/>')

    # Shemagh scarf
    parts.append(
        f'<path d="M 241,106 Q 261,120 281,107 Q 278,124 260,126 Q 243,124 241,106 Z" fill="{c["scarf_base"]}"/>'
    )
    parts.append(brush_ribbon([(246, 113), (261, 119), (275, 113)], 2.2, c["scarf_dark"], 0.85, rng=rng))

    # Hood raised up
    parts.append(
        f'<path d="M 237,108 Q 234,76 260,73 Q 287,76 284,108 Q 261,115 237,108 Z" fill="{c["parka_light"]}"/>'
    )
    parts.append(
        f'<path d="M 260,73 Q 287,76 284,108 L 272,107 Q 275,84 260,79 Z" fill="{c["parka_shadow"]}" opacity="0.6"/>'
    )
    # White balaclava face
    parts.append(f'<ellipse cx="264" cy="95" rx="13" ry="14" fill="{c["balaclava"]}"/>')
    # Dark wraparound tactical goggles
    parts.append(
        f'<path d="M 253,88 Q 266,86 278,89 L 277,97 Q 266,99 254,96 Z" fill="{c["goggle_frame"]}"/>'
    )
    parts.append(
        f'<path d="M 255,90 Q 266,89 276,91 L 275,95 Q 266,96 256,94 Z" fill="{c["goggle_lens2"]}"/>'
    )
    parts.append(f'<line x1="258" y1="91" x2="265" y2="91" stroke="{c["goggle_glint"]}" stroke-width="1.5" opacity="0.8"/>')
    # Rim light along hood & right edge
    parts.append(brush_ribbon([(264, 73), (282, 82), (288, 114)], 2.2, c["rim_light"], 0.65, rng=rng))
    parts.append('</g>')

    # 3 discrete stop-motion micro-frames for Clip 1 (snow, wind, scarf flutter)
    t0, t1 = CLIPS[0][1], CLIPS[0][2]
    for fi in range(3):
        flutter = [0, 5, -3][fi]
        mf = [
            f'<g opacity="0">',
            discrete_microframe_anim(t0, t1, fi, 3, 0.36),
            # Fluttering scarf tail in the wind
            brush_ribbon([(245, 114), (226, 118 + flutter), (208, 122 + flutter * 1.3)], 4.5, c["scarf_base"], 0.9, rng=random.Random(110 + fi)),
            brush_ribbon([(244, 115), (222, 120 + flutter)], 1.6, c["scarf_dark"], 0.75, rng=random.Random(120 + fi)),
            snow_microframe(c, seed=130 + fi, count=40, wind_dx=34, wind_dy=9, streak_count=9),
            '</g>',
        ]
        parts.append("\n".join(mf))

    return f'<g id="clip1" opacity="0">{discrete_clip_anim(t0, t1)}\n' + "\n".join(parts) + "\n</g>"


# ---------------------------------------------------------------------------
# CLIP 2: Medium Close-Up — Upper Body, Hood, Goggles, Shemagh & Rifle Bag
# ---------------------------------------------------------------------------
def build_clip2(c: Dict[str, str], is_night: bool) -> str:
    rng = random.Random(201)
    parts = []
    parts.append(painterly_sky(c, rng, (740, 68), is_night))

    # Soft bokeh-like snowy pines in background (like the user's reference photo!)
    bg_rng = random.Random(202)
    for px, py, sc in [(70, 310, 1.9), (190, 320, 1.5), (710, 315, 1.7), (835, 325, 2.0)]:
        parts.append(f'<g opacity="0.65" filter="url(#paintSoft)">{pine_tree(px, py, sc, c, bg_rng, snow_heavy=0.92)}</g>')

    # Snowbank edge on far right (echoing the reference image composition)
    parts.append(
        f'<path d="M 745,320 Q 730,210 770,120 Q 800,55 900,38 L 900,320 Z" '
        f'fill="{c["snow_bright"]}" opacity="0.82" filter="url(#paint)"/>'
    )
    parts.append(brush_ribbon([(755, 290), (765, 180), (795, 90)], 14, c["snow_shadow"], 0.4, rng=rng))

    # --- HUNTER UPPER BODY (centered x~445, hero medium close-up) ---
    parts.append('<g filter="url(#paint)">')

    # Long rifle bag protruding diagonally behind left shoulder
    parts.append(
        f'<path d="M 285,38 L 325,26 L 418,225 L 368,245 Z" fill="{c["bag_base"]}"/>'
    )
    parts.append(
        f'<path d="M 296,36 L 316,30 L 404,224 L 386,232 Z" fill="{c["bag_light"]}" opacity="0.65"/>'
    )
    parts.append(f'<rect x="280" y="24" width="44" height="18" rx="4" transform="rotate(-17 302 33)" fill="{c["bag_dark"]}"/>')
    parts.append(brush_ribbon([(315, 86), (348, 72)], 5, c["bag_dark"], 0.9, rng=rng))
    parts.append(brush_ribbon([(342, 144), (376, 130)], 5, c["bag_dark"], 0.9, rng=rng))

    # Shoulders & winter snow-camo parka torso
    parts.append(
        f'<path d="M 255,320 Q 268,215 335,186 Q 445,162 555,188 Q 622,216 638,320 Z" fill="{c["parka_light"]}"/>'
    )
    # Sculpted painterly jacket folds & shadows
    parts.append(
        f'<path d="M 465,182 Q 555,188 622,216 L 638,320 L 495,320 Q 488,245 465,182 Z" '
        f'fill="{c["parka_mid"]}" opacity="0.72"/>'
    )
    parts.append(
        f'<path d="M 262,320 Q 280,235 335,205 L 352,320 Z" fill="{c["parka_shadow"]}" opacity="0.55"/>'
    )
    # Rich snow-camo pattern across jacket
    parts.append(camo_patches((295, 200, 600, 315), c, random.Random(203), count=28, scale=1.05))
    # Jacket crease strokes
    parts.append(brush_ribbon([(330, 210), (350, 265), (340, 315)], 5, c["parka_dark"], 0.55, rng=rng))
    parts.append(brush_ribbon([(558, 212), (535, 268), (545, 315)], 5, c["parka_dark"], 0.55, rng=rng))

    # Tactical straps & pouches
    parts.append(brush_ribbon([(356, 185), (415, 250), (495, 318)], 14, c["strap"], 0.9, rng=rng))
    parts.append(brush_ribbon([(360, 186), (418, 250), (496, 316)], 4, c["bag_light"], 0.5, rng=rng))
    parts.append(f'<rect x="505" y="255" width="44" height="58" rx="5" fill="{c["bag_base"]}" stroke="{c["bag_dark"]}" stroke-width="2.5"/>')
    parts.append(f'<line x1="505" y1="274" x2="549" y2="274" stroke="{c["bag_dark"]}" stroke-width="3"/>')

    # Patterned Shemagh Scarf around neck (inspired directly by reference photo)
    parts.append(
        f'<path d="M 358,175 Q 445,222 532,178 Q 525,230 445,244 Q 368,232 358,175 Z" fill="{c["scarf_base"]}"/>'
    )
    # Woven check pattern strokes on shemagh
    for sx in range(375, 515, 16):
        parts.append(brush_ribbon([(sx, 192), (sx + 10, 224)], 2.6, c["scarf_dark"], 0.72, rng=rng))
        parts.append(brush_ribbon([(sx + 8, 190), (sx - 2, 222)], 2.2, c["scarf_dark"], 0.62, rng=rng))

    # Raised Hood (thick winter parka hood)
    parts.append(
        f'<path d="M 352,186 Q 344,72 446,60 Q 548,72 540,186 Q 492,208 446,206 Q 400,208 352,186 Z" '
        f'fill="{c["parka_light"]}"/>'
    )
    parts.append(
        f'<path d="M 455,62 Q 546,74 540,186 L 508,184 Q 515,96 455,78 Z" fill="{c["parka_shadow"]}" opacity="0.65"/>'
    )
    parts.append(camo_patches((360, 74, 526, 175), c, random.Random(204), count=10, scale=0.75))

    # Inner dark shadow of hood opening
    parts.append(
        f'<ellipse cx="446" cy="134" rx="68" ry="62" fill="{c["parka_dark"]}" opacity="0.72"/>'
    )

    # Tactical headset earcups peeking inside hood (from reference photo!)
    parts.append(f'<ellipse cx="384" cy="132" rx="14" ry="24" fill="{c["headset"]}" stroke="{c["bag_dark"]}" stroke-width="2"/>')
    parts.append(f'<ellipse cx="508" cy="132" rx="14" ry="24" fill="{c["headset"]}" stroke="{c["bag_dark"]}" stroke-width="2"/>')
    parts.append(
        f'<path d="M 384,112 Q 446,68 508,112" fill="none" stroke="{c["headset"]}" stroke-width="9" stroke-linecap="round"/>'
    )

    # White balaclava covering head & lower face
    parts.append(f'<ellipse cx="446" cy="134" rx="54" ry="56" fill="{c["balaclava"]}"/>')
    parts.append(brush_ribbon([(408, 160), (446, 172), (484, 158)], 4, c["balaclava_sh"], 0.7, rng=rng))
    parts.append(brush_ribbon([(416, 172), (446, 182), (476, 170)], 3, c["balaclava_sh"], 0.55, rng=rng))

    # Dark wraparound tactical goggles
    parts.append(
        f'<path d="M 389,116 Q 446,108 503,116 L 498,144 Q 470,152 454,142 Q 446,136 438,142 Q 422,152 394,144 Z" '
        f'fill="{c["goggle_frame"]}"/>'
    )
    parts.append(
        f'<path d="M 396,121 Q 446,115 496,121 L 492,140 Q 469,146 454,137 Q 446,131 438,137 Q 423,146 400,140 Z" '
        f'fill="url(#goggleGrad)"/>'
    )
    # Crisp painterly reflections on goggles
    parts.append(brush_ribbon([(406, 126), (432, 123)], 3.2, c["goggle_glint"], 0.72, rng=rng))
    parts.append(brush_ribbon([(464, 124), (486, 127)], 2.6, c["goggle_glint"], 0.62, rng=rng))
    # Mic boom from headset
    parts.append(brush_ribbon([(502, 146), (486, 162), (468, 165)], 2.8, c["bag_dark"], 0.9, rng=rng))

    # Luminous paint-on-glass rim highlight on right hood/shoulder
    parts.append(brush_ribbon([(466, 62), (528, 92), (540, 178)], 3.8, c["rim_light"], 0.62, rng=rng))
    parts.append('</g>')

    # 3 stop-motion micro-frames for Clip 2
    t0, t1 = CLIPS[1][1], CLIPS[1][2]
    for fi in range(3):
        shift = [0, 3, -2][fi]
        mf = [
            '<g opacity="0">',
            discrete_microframe_anim(t0, t1, fi, 3, 0.36),
            # Subtle breath mist / wind swirl past face
            brush_ribbon([(455, 166), (492 + shift * 3, 160 - fi * 3), (535, 148)], 7, c["snow_flake"], 0.22, rng=random.Random(210 + fi)),
            snow_microframe(c, seed=220 + fi, count=48, wind_dx=38, wind_dy=12, streak_count=10),
            '</g>',
        ]
        parts.append("\n".join(mf))

    return f'<g id="clip2" opacity="0">{discrete_clip_anim(t0, t1)}\n' + "\n".join(parts) + "\n</g>"


# ---------------------------------------------------------------------------
# CLIP 3: Extreme Close-Up — Directly in Front of Hunter's Face & Goggles
# ---------------------------------------------------------------------------
def build_clip3(c: Dict[str, str], is_night: bool) -> str:
    rng = random.Random(301)
    parts = []
    parts.append(painterly_sky(c, rng, (450, 40), is_night))

    # Dramatic close-up framing: hood fills left & right sides
    parts.append('<g filter="url(#paint)">')
    parts.append(
        f'<path d="M 145,320 Q 155,15 450,2 Q 745,15 755,320 Z" fill="{c["parka_light"]}"/>'
    )
    parts.append(
        f'<path d="M 480,4 Q 740,20 755,320 L 635,320 Q 640,90 480,32 Z" fill="{c["parka_shadow"]}" opacity="0.65"/>'
    )
    parts.append(camo_patches((165, 25, 735, 300), c, random.Random(302), count=22, scale=1.55))

    # Deep hood shadow opening
    parts.append(f'<ellipse cx="450" cy="182" rx="212" ry="165" fill="{c["parka_dark"]}" opacity="0.78"/>')

    # Headset cups on left & right edge of face
    parts.append(f'<ellipse cx="268" cy="168" rx="34" ry="62" fill="{c["headset"]}" stroke="{c["bag_dark"]}" stroke-width="4"/>')
    parts.append(f'<ellipse cx="632" cy="168" rx="34" ry="62" fill="{c["headset"]}" stroke="{c["bag_dark"]}" stroke-width="4"/>')

    # White balaclava face
    parts.append(f'<ellipse cx="450" cy="182" rx="168" ry="158" fill="{c["balaclava"]}"/>')
    # Sculpted fabric folds over nose & mouth
    parts.append(brush_ribbon([(330, 232), (450, 258), (570, 230)], 8, c["balaclava_sh"], 0.65, rng=rng))
    parts.append(brush_ribbon([(355, 262), (450, 282), (545, 260)], 6, c["balaclava_sh"], 0.55, rng=rng))
    parts.append(brush_ribbon([(385, 68), (450, 56), (515, 68)], 5, c["balaclava_sh"], 0.45, rng=rng))

    # Shemagh scarf edge along bottom
    parts.append(
        f'<path d="M 225,288 Q 450,336 675,288 L 690,320 L 210,320 Z" fill="{c["scarf_base"]}"/>'
    )
    for sx in range(255, 645, 26):
        parts.append(brush_ribbon([(sx, 294), (sx + 16, 320)], 4, c["scarf_dark"], 0.72, rng=rng))

    # --- MASSIVE DARK TACTICAL GOGGLES (Centerpiece of Clip 3) ---
    # Goggle strap
    parts.append(f'<rect x="262" y="128" width="376" height="44" rx="10" fill="{c["goggle_frame"]}"/>')
    # Outer tactical frame
    parts.append(
        f'<path d="M 285,112 Q 450,90 615,112 L 600,196 Q 528,218 474,190 Q 450,174 426,190 Q 372,218 300,196 Z" '
        f'fill="{c["goggle_frame"]}" stroke="{c["bag_light"]}" stroke-width="3"/>'
    )
    # Dark reflective visor lens
    parts.append(
        f'<path d="M 302,124 Q 450,106 598,124 L 586,184 Q 524,202 474,177 Q 450,162 426,177 Q 376,202 314,184 Z" '
        f'fill="url(#goggleGrad)"/>'
    )
    # Reflected snowy mountain & pine horizon INSIDE the goggles!
    parts.append(
        f'<path d="M 314,174 L 352,150 L 392,164 L 448,142 L 505,162 L 552,146 L 586,172 L 584,183 '
        f'Q 524,198 474,175 Q 450,160 426,175 Q 376,198 314,183 Z" '
        f'fill="{c["goggle_glint"]}" opacity="0.22"/>'
    )
    # Bright horizon glow line inside lens
    parts.append(brush_ribbon([(325, 140), (410, 130)], 5.5, c["goggle_glint"], 0.65, rng=rng))
    parts.append(brush_ribbon([(495, 132), (572, 142)], 4.5, c["goggle_glint"], 0.55, rng=rng))
    # Subtle painterly frost specks on goggle frame
    for fx, fy in [(302, 118), (588, 120), (450, 108), (340, 198), (562, 195)]:
        parts.append(f'<circle cx="{fx}" cy="{fy}" r="3.2" fill="{c["snow_bright"]}" opacity="0.75"/>')
    parts.append('</g>')

    # 3 stop-motion micro-frames for Clip 3 (lens glint shift + heavy close-up snow)
    t0, t1 = CLIPS[2][1], CLIPS[2][2]
    for fi in range(3):
        gx = [0, 18, 36][fi]
        mf = [
            '<g opacity="0">',
            discrete_microframe_anim(t0, t1, fi, 3, 0.35),
            # Shifting painterly glint across visor
            brush_ribbon([(340 + gx, 134), (370 + gx, 178)], 12, c["goggle_glint"], 0.24, rng=random.Random(310 + fi)),
            brush_ribbon([(515 + gx * 0.5, 134), (535 + gx * 0.5, 176)], 8, c["goggle_glint"], 0.18, rng=random.Random(320 + fi)),
            snow_microframe(c, seed=330 + fi, count=36, wind_dx=46, wind_dy=14, streak_count=11),
            '</g>',
        ]
        parts.append("\n".join(mf))

    return f'<g id="clip3" opacity="0">{discrete_clip_anim(t0, t1)}\n' + "\n".join(parts) + "\n</g>"


# ---------------------------------------------------------------------------
# CLIP 4: High-Angle Back View — Overlooking Snowy Pine Valley + Yellow Text
# ---------------------------------------------------------------------------
def build_clip4(c: Dict[str, str], is_night: bool) -> str:
    rng = random.Random(401)
    parts = []
    parts.append(painterly_sky(c, rng, (760, 56), is_night))

    # High-angle horizon: distant snowy peaks high up in the frame
    parts.append(
        f'<path d="M 0,108 L 140,68 L 280,96 L 440,54 L 610,92 L 770,58 L 900,88 L 900,320 L 0,320 Z" '
        f'fill="{c["far_mtn"]}" opacity="0.9" filter="url(#paint)"/>'
    )
    parts.append(
        f'<path d="M 0,136 L 210,102 L 395,128 L 575,94 L 745,124 L 900,104 L 900,320 L 0,320 Z" '
        f'fill="{c["mid_mtn"]}" opacity="0.88" filter="url(#paint)"/>'
    )

    # Expansive snowy valley sweeping downward from high angle
    parts.append(
        f'<path d="M 0,145 Q 320,126 600,148 Q 770,162 900,142 L 900,320 L 0,320 Z" '
        f'fill="{c["valley_base"]}" filter="url(#paint)"/>'
    )
    # Valley contours / frozen river / snow ridges
    parts.append(
        brush_ribbon([(360, 152), (520, 188), (640, 232), (820, 275)], 26, c["valley_mist"], 0.55, rng=rng)
    )
    parts.append(
        brush_ribbon([(410, 175), (565, 212), (710, 255), (890, 295)], 14, c["snow_bright"], 0.45, rng=rng)
    )

    # Dense valley of white-frosted pine trees (layered far → mid → near)
    pine_rng = random.Random(402)
    # Far row (tiny snowy pines)
    for px in range(280, 895, 36):
        py = pine_rng.uniform(156, 186)
        parts.append(pine_tree(px + pine_rng.uniform(-10, 10), py, pine_rng.uniform(0.32, 0.46), c, pine_rng, snow_heavy=0.92))
    # Mid row
    for px in range(310, 895, 48):
        py = pine_rng.uniform(202, 245)
        parts.append(pine_tree(px + pine_rng.uniform(-14, 14), py, pine_rng.uniform(0.55, 0.78), c, pine_rng, snow_heavy=0.9))
    # Near valley row (lush snowy white pines)
    for px in range(360, 890, 62):
        py = pine_rng.uniform(265, 315)
        parts.append(pine_tree(px + pine_rng.uniform(-16, 16), py, pine_rng.uniform(0.85, 1.15), c, pine_rng, snow_heavy=0.92))
    # Left-side cliff pines framing hunter
    parts.append(pine_tree(42, 298, 1.15, c, pine_rng, snow_heavy=0.92))
    parts.append(pine_tree(96, 268, 0.85, c, pine_rng, snow_heavy=0.90))

    # Foreground cliff rim at bottom-left where hunter stands
    parts.append(
        f'<path d="M 0,255 Q 160,242 320,275 L 365,320 L 0,320 Z" '
        f'fill="{c["snow_bright"]}" filter="url(#paint)"/>'
    )
    parts.append(brush_ribbon([(15, 272), (170, 266), (315, 286)], 12, c["snow_shadow"], 0.55, rng=rng))

    # --- HUNTER FROM BEHIND & SLIGHTLY ABOVE (left-center, x~215) ---
    parts.append('<g filter="url(#paint)">')
    # Back of winter snow-camo parka (wide shoulders seen from high angle)
    parts.append(
        f'<path d="M 102,320 Q 112,208 164,174 Q 222,154 282,176 Q 326,210 338,320 Z" '
        f'fill="{c["parka_light"]}"/>'
    )
    # Back shading & folds
    parts.append(
        f'<path d="M 102,320 Q 116,214 164,174 L 195,182 Q 166,240 162,320 Z" '
        f'fill="{c["parka_shadow"]}" opacity="0.65"/>'
    )
    parts.append(
        f'<path d="M 255,176 Q 322,208 338,320 L 288,320 Q 282,240 255,176 Z" '
        f'fill="{c["parka_mid"]}" opacity="0.6"/>'
    )
    # Snow-camo brushwork on back of parka
    parts.append(camo_patches((125, 185, 318, 312), c, random.Random(403), count=22, scale=0.95))

    # Back of raised hood (seen from slightly above)
    parts.append(
        f'<path d="M 164,178 Q 158,92 222,82 Q 286,92 280,178 Q 222,198 164,178 Z" '
        f'fill="{c["parka_light"]}"/>'
    )
    parts.append(
        f'<path d="M 164,178 Q 158,92 222,82 L 216,184 Z" fill="{c["parka_mid"]}" opacity="0.55"/>'
    )
    # Hood seam & creases
    parts.append(brush_ribbon([(222, 84), (222, 134), (220, 178)], 4, c["parka_shadow"], 0.65, rng=rng))
    parts.append(brush_ribbon([(174, 166), (222, 186), (272, 166)], 5, c["parka_dark"], 0.5, rng=rng))
    # Rim light on top of hood & right shoulder
    parts.append(brush_ribbon([(196, 84), (248, 86), (282, 128)], 3.8, c["rim_light"], 0.72, rng=rng))
    parts.append(brush_ribbon([(278, 174), (318, 208), (334, 285)], 3.2, c["rim_light"], 0.55, rng=rng))

    # Prominent LONG RIFLE BAG slung diagonally across hunter's back!
    parts.append(
        f'<path d="M 118,128 L 154,112 L 298,320 L 244,320 Z" fill="{c["bag_base"]}"/>'
    )
    parts.append(
        f'<path d="M 130,124 L 146,116 L 284,320 L 266,320 Z" fill="{c["bag_light"]}" opacity="0.65"/>'
    )
    # Top muzzle cap, tactical straps & side pouch on rifle bag
    parts.append(
        f'<rect x="112" y="110" width="42" height="20" rx="5" transform="rotate(-24 133 120)" fill="{c["bag_dark"]}"/>'
    )
    parts.append(brush_ribbon([(144, 168), (178, 152)], 5, c["bag_dark"], 0.9, rng=rng))
    parts.append(brush_ribbon([(178, 222), (214, 204)], 5, c["bag_dark"], 0.9, rng=rng))
    parts.append(brush_ribbon([(215, 278), (254, 258)], 5, c["bag_dark"], 0.9, rng=rng))
    # Sling strap over right shoulder
    parts.append(brush_ribbon([(264, 174), (242, 232), (204, 272)], 10, c["strap"], 0.85, rng=rng))
    parts.append('</g>')

    # --- BRIGHT YELLOW "the trouble-shooter" TYPOGRAPHY (Right of hunter) ---
    # Subtle painterly dark backing smear behind text so bright yellow pops in BOTH Day & Night!
    back_op = "0.52" if not is_night else "0.38"
    parts.append(
        f'<g filter="url(#paint)">'
        f'<path d="M 382,164 Q 585,152 848,166 Q 858,198 842,216 Q 600,224 388,214 Q 374,190 382,164 Z" '
        f'fill="{c["text_shadow"]}" opacity="{back_op}"/>'
        f'</g>'
    )

    # 3 stop-motion micro-frames for Clip 4 (text boil + painterly yellow underline + snowfall)
    t0, t1 = CLIPS[3][1], CLIPS[3][2]
    for fi in range(3):
        tx = [0.0, 1.4, -1.1][fi]
        ty = [0.0, -1.0, 1.2][fi]
        mf = [
            '<g opacity="0">',
            discrete_microframe_anim(t0, t1, fi, 3, 0.38),
            # Snow behind text
            snow_microframe(c, seed=420 + fi, count=46, wind_dx=32, wind_dy=10, streak_count=10),
            # Electric bright yellow hand-painted title with subtle low-FPS boil
            f'<g transform="translate({fmt(tx)},{fmt(ty)})">',
            f'<text x="615" y="198" text-anchor="middle" '
            f'font-family="\'Trebuchet MS\', \'Segoe UI\', \'Arial Black\', sans-serif" '
            f'font-size="40" font-weight="900" font-style="italic" letter-spacing="1.2" '
            f'fill="{c["text_outline"]}" stroke="{c["text_outline"]}" stroke-width="7" '
            f'stroke-linejoin="round" opacity="0.92">the trouble-shooter</text>',
            f'<text x="615" y="198" text-anchor="middle" '
            f'font-family="\'Trebuchet MS\', \'Segoe UI\', \'Arial Black\', sans-serif" '
            f'font-size="40" font-weight="900" font-style="italic" letter-spacing="1.2" '
            f'fill="{c["text_yellow"]}" filter="url(#paintText)">the trouble-shooter</text>',
            # Painterly bright yellow brush underline
            brush_ribbon(
                [(418, 214), (545, 210 + fi * 1.2), (695, 215 - fi * 0.8), (812, 211)],
                4.8,
                c["text_yellow"],
                0.92,
                jitter=1.2,
                rng=random.Random(440 + fi),
            ),
            # Small yellow brush flick accent
            brush_ribbon(
                [(790, 160), (826, 152 + fi)],
                3.2,
                c["text_yellow_hi"],
                0.85,
                rng=random.Random(450 + fi),
            ),
            '</g>',
            '</g>',
        ]
        parts.append("\n".join(mf))

    return f'<g id="clip4" opacity="0">{discrete_clip_anim(t0, t1)}\n' + "\n".join(parts) + "\n</g>"


def build_svg(theme_name: str) -> str:
    c = THEMES[theme_name]
    is_night = theme_name == "night"

    defs = f"""  <defs>
    <clipPath id="frameClip">
      <rect x="0" y="0" width="{W}" height="{H}" rx="14" ry="14"/>
    </clipPath>

    <linearGradient id="skyGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{c['sky_top']}"/>
      <stop offset="55%" stop-color="{c['sky_mid']}"/>
      <stop offset="100%" stop-color="{c['sky_bot']}"/>
    </linearGradient>

    <radialGradient id="celestialGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{c['celestial_glow']}" stop-opacity="0.85"/>
      <stop offset="55%" stop-color="{c['celestial_glow']}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{c['celestial_glow']}" stop-opacity="0"/>
    </radialGradient>

    <linearGradient id="goggleGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{c['goggle_lens1']}"/>
      <stop offset="50%" stop-color="{c['goggle_lens2']}"/>
      <stop offset="100%" stop-color="{c['goggle_lens1']}"/>
    </linearGradient>

    <radialGradient id="vignetteGrad" cx="50%" cy="50%" r="70%">
      <stop offset="58%" stop-color="{c['vignette']}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{c['vignette']}" stop-opacity="{'0.52' if is_night else '0.26'}"/>
    </radialGradient>

    <!-- Paint-on-glass organic brush edge displacement -->
    <filter id="paint" x="-4%" y="-4%" width="108%" height="108%">
      <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="7" result="noise"/>
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="3.8" xChannelSelector="R" yChannelSelector="G"/>
    </filter>

    <filter id="paintSoft" x="-6%" y="-6%" width="112%" height="112%">
      <feTurbulence type="fractalNoise" baseFrequency="0.025" numOctaves="2" seed="11" result="noise"/>
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="5.5" xChannelSelector="R" yChannelSelector="G"/>
    </filter>

    <filter id="paintText" x="-3%" y="-10%" width="106%" height="120%">
      <feTurbulence type="fractalNoise" baseFrequency="0.06" numOctaves="2" seed="3" result="noise"/>
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="1.8" xChannelSelector="R" yChannelSelector="G"/>
    </filter>
  </defs>"""

    clip1 = build_clip1(c, is_night)
    clip2 = build_clip2(c, is_night)
    clip3 = build_clip3(c, is_night)
    clip4 = build_clip4(c, is_night)

    # Subtle glass-grain brushstroke texture overlay (static across scene)
    glass_rng = random.Random(909)
    glass_lines = "\n".join(
        brush_ribbon(
            [(glass_rng.uniform(0, W), glass_rng.uniform(0, H)),
             (glass_rng.uniform(0, W), glass_rng.uniform(0, H))],
            width=glass_rng.uniform(18, 45),
            color=c["sky_stroke3"],
            opacity=0.04,
            rng=glass_rng,
        )
        for _ in range(10)
    )

    return f"""<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="the trouble-shooter stop-motion banner ({theme_name})">
{defs}
  <g clip-path="url(#frameClip)">
{clip1}
{clip2}
{clip3}
{clip4}
    <!-- Subtle backlit glass texture & painterly vignette -->
    <g pointer-events="none">
{glass_lines}
      <rect width="{W}" height="{H}" fill="url(#vignetteGrad)"/>
    </g>
  </g>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="13.5" ry="13.5" fill="none" stroke="{c['frame_border']}" stroke-width="1.5" opacity="0.65"/>
</svg>
"""


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    assets_dir = root / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    for theme in ("day", "night"):
        out_path = assets_dir / f"troubleshooter-{theme}.svg"
        svg_text = build_svg(theme)
        out_path.write_text(svg_text, encoding="utf-8")
        size_kb = out_path.stat().st_size / 1024
        print(f"Generated {out_path} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
