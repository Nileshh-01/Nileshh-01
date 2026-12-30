#!/usr/bin/env python3
"""Generate custom animated SVGs (light & dark) for Nileshh-01's GitHub Profile.

Visual world: graph-paper sketchbook x thermal-printer receipt x ink pen-plotter.
Grounded directly in Nilesh's own portfolio (portfolio-nil-556.vercel.app).

Zero JS, zero external fonts, zero third-party image APIs.
"""

from __future__ import annotations

import datetime as dt
import heapq
import html
import json
import math
import os
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
USERNAME = "Nileshh-01"
REAL_EMAIL = "nileshboddhul1114@gmail.com"

# Exclude AI-generated repos from self-built language percentages
EXCLUDED_REPOS = {"TangentFour", "LifeSphere"}

THEMES = {
    "light": {
        "paper": "#F4F3EE",
        "sheet": "#FAF9F5",
        "grid": "#DFDDD5",
        "grid_major": "#CECBC1",
        "ink": "#111110",
        "ink_soft": "#3D3B36",
        "graphite": "#5F5C54",
        "rule": "#BDBAB0",
        "oxblood": "#5C1A1D",
        "oxblood_wash": "#EFE3E3",
        "blue": "#1E3A5F",
        "blue_wash": "#D3DEE8",
        "blue_wash2": "#9CB4CA",
        "wall": "#1A1A18",
        "hatch": "#3E3D39",
        "shadow": "rgba(17,17,16,0.10)",
        "scan_tint": "rgba(92,26,29,0.12)",
    },
    "dark": {
        "paper": "#111110",
        "sheet": "#181816",
        "grid": "#1E1E1C",
        "grid_major": "#2B2B27",
        "ink": "#ECEAE3",
        "ink_soft": "#C9C6BD",
        "graphite": "#9A968C",
        "rule": "#383732",
        "oxblood": "#C45753",
        "oxblood_wash": "#2D1C1B",
        "blue": "#7AA2C8",
        "blue_wash": "#1B2530",
        "blue_wash2": "#2C4359",
        "wall": "#ECEAE3",
        "hatch": "#C9C6BD",
        "shadow": "rgba(0,0,0,0.42)",
        "scan_tint": "rgba(196,87,83,0.18)",
    },
}

FONT_MONO = (
    "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "
    "'Liberation Mono', 'Courier New', monospace"
)
FONT_DISPLAY = (
    "'Helvetica Neue', Arial, -apple-system, BlinkMacSystemFont, sans-serif"
)


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def nbsp(s: str) -> str:
    return esc(s.replace(" ", "\u00a0"))


def fetch_github_stats() -> dict:
    headers = {"User-Agent": f"{USERNAME}-profile-generator"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    fallback = {
        "login": USERNAME,
        "public_repos": 17,
        "recent_pushes": 39,
        "langs": [
            ("JavaScript", 33.7),
            ("CSS", 30.0),
            ("C++", 24.1),
            ("HTML", 12.2),
        ],
        "joined": "Sep 2024",
        "updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
    }

    def get_json(url: str):
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=12) as resp:
            return json.loads(resp.read().decode("utf-8"))

    try:
        user = get_json(f"https://api.github.com/users/{USERNAME}")
        repos = get_json(f"https://api.github.com/users/{USERNAME}/repos?per_page=100")
        events = get_json(f"https://api.github.com/users/{USERNAME}/events/public?per_page=100")

        lang_sizes: dict[str, int] = {}
        repo_count = 0
        for r in repos:
            if r.get("fork"):
                continue
            repo_count += 1
            if r.get("name") in EXCLUDED_REPOS:
                continue
            lang = r.get("language")
            if lang and lang != "TypeScript":
                lang_sizes[lang] = lang_sizes.get(lang, 0) + max(int(r.get("size", 1)), 1)

        total_size = sum(lang_sizes.values()) or 1
        langs = sorted(
            [(k, round(v * 100.0 / total_size, 1)) for k, v in lang_sizes.items()],
            key=lambda x: -x[1],
        )[:4]

        commit_events = sum(
            max(len(e.get("payload", {}).get("commits", [])), 1)
            for e in events
            if e.get("type") == "PushEvent"
        )

        created = user.get("created_at", "2024-09-23T00:00:00Z")[:7]
        try:
            joined = dt.datetime.strptime(created, "%Y-%m").strftime("%b %Y")
        except ValueError:
            joined = "Sep 2024"

        return {
            "login": user.get("login", USERNAME),
            "public_repos": int(user.get("public_repos", repo_count)),
            "recent_pushes": commit_events,
            "langs": langs or fallback["langs"],
            "joined": joined,
            "updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
        }
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as exc:
        print(f"[warn] GitHub API fallback used: {exc}")
        return fallback


def graph_paper_defs(pid: str, t: dict) -> str:
    return f'''    <pattern id="{pid}_sm" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t["grid"]}" stroke-width="0.8"/>
    </pattern>
    <pattern id="{pid}_lg" width="120" height="120" patternUnits="userSpaceOnUse">
      <rect width="120" height="120" fill="url(#{pid}_sm)"/>
      <path d="M 120 0 L 0 0 0 120" fill="none" stroke="{t["grid_major"]}" stroke-width="0.9"/>
    </pattern>'''


def reg_mark(x: float, y: float, color: str, s: float = 5.0) -> str:
    """Thin draftsman corner crosshair registration mark."""
    return (
        f'<path d="M {x-s} {y} H {x+s} M {x} {y-s} V {y+s}" '
        f'stroke="{color}" stroke-width="1"/>'
    )


# ---------------------------------------------------------------------------
# 1. Hero Title Sheet: Graph Paper + ASCII Ink Banner + 3D ASCII Saturn Frame
# ---------------------------------------------------------------------------
ASCII_NILESH = [
    "███╗   ██╗██╗██╗     ███████╗███████╗██╗  ██╗",
    "████╗  ██║██║██║     ██╔════╝██╔════╝██║  ██║",
    "██╔██╗ ██║██║██║     █████╗  ███████╗███████║",
    "██║╚██╗██║██║██║     ██╔══╝  ╚════██║██╔══██║",
    "██║ ╚████║██║███████╗███████╗███████║██║  ██║",
    "╚═╝  ╚═══╝╚═╝╚══════╝╚══════╝╚══════╝╚═╝  ╚═╝",
]


def render_ascii_saturn_frame(theta: float, cols: int = 40, rows: int = 18) -> tuple[list[str], list[str]]:
    """Z-buffered 3D rotating tilted Saturn with Cassini gap."""
    chars = " .:-=+*#%@"
    zbuf = [[-1e9] * cols for _ in range(rows)]
    p_grid = [[" "] * cols for _ in range(rows)]
    r_grid = [[" "] * cols for _ in range(rows)]

    tilt_x = 0.42
    tilt_z = -0.27 + 0.14 * math.sin(theta)
    cx_t, sx_t = math.cos(tilt_x), math.sin(tilt_x)
    cz_t, sz_t = math.cos(tilt_z), math.sin(tilt_z)
    cy_t, sy_t = math.cos(theta), math.sin(theta)

    lx, ly, lz = 0.58, -0.52, 0.62
    ln = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ln, ly / ln, lz / ln

    def project(x: float, y: float, z: float):
        x1 = x * cy_t + z * sy_t
        z1 = -x * sy_t + z * cy_t
        y1 = y
        y2 = y1 * cx_t - z1 * sx_t
        z2 = y1 * sx_t + z1 * cx_t
        x2 = x1
        x3 = x2 * cz_t - y2 * sz_t
        y3 = x2 * sz_t + y2 * cz_t
        dist = 5.8
        inv = 1.0 / (dist - z2)
        sx = int(round((cols - 1) / 2.0 + x3 * 43.0 * inv))
        sy = int(round((rows - 1) / 2.0 + y3 * 20.5 * inv))
        return sx, sy, z2

    def rot_normal(nx: float, ny: float, nz: float):
        x1 = nx * cy_t + nz * sy_t
        z1 = -nx * sy_t + nz * cy_t
        y1 = ny
        y2 = y1 * cx_t - z1 * sx_t
        z2 = y1 * sx_t + z1 * cx_t
        x2 = x1
        return x2 * cz_t - y2 * sz_t, x2 * sz_t + y2 * cz_t, z2

    # Sphere body (ink)
    R = 0.96
    for i in range(60):
        phi = -math.pi / 2 + math.pi * (i / 59.0)
        cp, sp = math.cos(phi), math.sin(phi)
        band = 0.85 + 0.20 * math.sin(phi * 11.0 + 0.3)
        for j in range(104):
            lam = 2 * math.pi * (j / 104.0)
            nx, ny, nz = cp * math.cos(lam), sp, cp * math.sin(lam)
            sx, sy, pz = project(R * nx, R * ny, R * nz)
            if 0 <= sx < cols and 0 <= sy < rows and pz > zbuf[sy][sx]:
                rnx, rny, rnz = rot_normal(nx, ny, nz)
                if rnz < -0.04:
                    continue
                lum = max(0.0, (rnx * lx + rny * ly + rnz * lz)) * band
                idx = min(len(chars) - 1, max(1, int(round(lum * (len(chars) - 1)))))
                zbuf[sy][sx] = pz
                p_grid[sy][sx] = chars[idx]
                r_grid[sy][sx] = " "

    # Rings with Cassini gap (oxblood pen)
    for ri in range(28):
        rad = 1.44 + (2.22 - 1.44) * (ri / 27.0)
        if 1.82 < rad < 1.94:
            continue
        for ai in range(190):
            ang = 2 * math.pi * (ai / 190.0)
            sx, sy, pz = project(rad * math.cos(ang), 0.0, rad * math.sin(ang))
            if 0 <= sx < cols and 0 <= sy < rows and pz > zbuf[sy][sx]:
                wave = 0.55 + 0.45 * math.sin(ang * 3.0 + theta * 2.0)
                ch = "=" if wave > 0.78 else ("~" if wave > 0.48 else "-")
                if rad > 1.94:
                    ch = ":" if wave > 0.55 else "."
                zbuf[sy][sx] = pz
                r_grid[sy][sx] = ch
                p_grid[sy][sx] = " "

    return (
        ["".join(row) for row in p_grid],
        ["".join(row) for row in r_grid],
    )


def build_hero_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 960, 356

    ascii_rows = "\n".join(
        f'    <text x="42" y="{104 + i*16.2:.1f}" font-family="{FONT_MONO}" font-size="13.8" '
        f'font-weight="700" xml:space="preserve" fill="{t["ink"]}">{nbsp(line)}</text>'
        for i, line in enumerate(ASCII_NILESH)
    )

    # Oxblood frame on the right mirroring Portfolio portrait frame
    fx, fy, fw, fh = 588, 34, 336, 288
    fcx = fx + fw / 2.0
    n_frames = 24
    dur = 2.88
    dt_frame = dur / n_frames
    pct = 100.0 / n_frames

    saturn_frames = []
    for f in range(n_frames):
        theta = 2 * math.pi * (f / n_frames)
        p_rows, r_rows = render_ascii_saturn_frame(theta)
        delay = -(dur - f * dt_frame)
        lines = []
        for ri, (pr, rr) in enumerate(zip(p_rows, r_rows)):
            ry = fy + 36 + ri * 12.0
            if pr.strip():
                lines.append(
                    f'<text x="{fcx:.1f}" y="{ry:.1f}" text-anchor="middle" fill="{t["ink"]}" xml:space="preserve">{nbsp(pr)}</text>'
                )
            if rr.strip():
                lines.append(
                    f'<text x="{fcx:.1f}" y="{ry:.1f}" text-anchor="middle" fill="{t["oxblood"]}" xml:space="preserve">{nbsp(rr)}</text>'
                )
        saturn_frames.append(
            f'    <g class="sat-fr" style="animation-delay:{delay:.3f}s">\n      '
            + "\n      ".join(lines)
            + "\n    </g>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Nilesh Boddhul graph-paper title sheet with rotating ASCII Saturn">
  <defs>
{graph_paper_defs("hero_" + theme_name, t)}
    <clipPath id="hAsciiClip"><rect x="34" y="84" width="520" height="114"/></clipPath>
  </defs>
  <style>
    .sat-fr {{
      opacity: 0;
      font-family: {FONT_MONO};
      font-size: 11px;
      font-weight: 700;
      animation: satLoop {dur:.2f}s step-end infinite;
    }}
    @keyframes satLoop {{
      0% {{ opacity: 1; }}
      {pct:.4f}% {{ opacity: 0; }}
    }}
    .plotter-sweep {{
      animation: sweepX 5.2s cubic-bezier(0.45, 0, 0.55, 1) infinite;
    }}
    @keyframes sweepX {{
      0% {{ transform: translateX(0px); }}
      50% {{ transform: translateX(486px); }}
      100% {{ transform: translateX(0px); }}
    }}
  </style>

  <!-- Full-bleed graph paper -->
  <rect width="{w}" height="{h}" fill="{t["paper"]}"/>
  <rect width="{w}" height="{h}" fill="url(#hero_{theme_name}_lg)"/>

  <!-- Hairline outer ink border + corner registration marks -->
  <rect x="12" y="12" width="{w-24}" height="{h-24}" fill="none" stroke="{t["ink"]}" stroke-width="1"/>
  {reg_mark(12, 12, t["ink"], 6)}
  {reg_mark(w-12, 12, t["ink"], 6)}
  {reg_mark(12, h-12, t["ink"], 6)}
  {reg_mark(w-12, h-12, t["ink"], 6)}

  <!-- Top subtle margin line -->
  <text x="42" y="54" font-family="{FONT_MONO}" font-size="11.5" fill="{t["graphite"]}">Nilesh Boddhul  /  github.com/Nileshh-01</text>
  <line x1="42" y1="68" x2="548" y2="68" stroke="{t["ink"]}" stroke-width="1.2"/>

  <!-- Block ASCII name in solid ink + moving oxblood plotter pen hairline -->
  <g clip-path="url(#hAsciiClip)">
{ascii_rows}
    <g class="plotter-sweep">
      <rect x="34" y="84" width="22" height="114" fill="{t["scan_tint"]}"/>
      <line x1="45" y1="84" x2="45" y2="198" stroke="{t["oxblood"]}" stroke-width="1.4"/>
      <polygon points="45,84 40,91 50,91" fill="{t["oxblood"]}"/>
    </g>
  </g>

  <line x1="42" y1="206" x2="548" y2="206" stroke="{t["rule"]}" stroke-width="1" stroke-dasharray="3 3"/>

  <!-- Honest, human copy in Nilesh's voice -->
  <text x="42" y="232" font-family="{FONT_MONO}" font-size="12" fill="{t["ink"]}">Third-year B.Tech, Chemical Engineering at NIT Warangal.</text>
  <text x="42" y="254" font-family="{FONT_MONO}" font-size="12" fill="{t["ink_soft"]}">Building web apps (React, Node, Express, PostgreSQL) and</text>
  <text x="42" y="274" font-family="{FONT_MONO}" font-size="12" fill="{t["ink_soft"]}">numerical C++ solvers. Past intern at IIT Indore.</text>

  <!-- Crisp oxblood-framed availability stamp (no rounded pill) -->
  <rect x="42" y="294" width="448" height="28" fill="{t["oxblood_wash"]}" stroke="{t["oxblood"]}" stroke-width="1"/>
  <rect x="52" y="303" width="7" height="10" fill="{t["oxblood"]}">
    <animate attributeName="opacity" values="1;0;1" dur="1.1s" calcMode="discrete" repeatCount="indefinite"/>
  </rect>
  <text x="68" y="312" font-family="{FONT_MONO}" font-size="11.2" font-weight="700" fill="{t["oxblood"]}">Open: part-time remote now, full-time from Apr 15, 2027</text>

  <!-- Right Oxblood Hairline Portrait Frame (signature nod to Portfolio!) -->
  <rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" fill="{t["sheet"]}" stroke="{t["oxblood"]}" stroke-width="1.4"/>
  {reg_mark(fx, fy, t["oxblood"], 5)}
  {reg_mark(fx+fw, fy, t["oxblood"], 5)}
  {reg_mark(fx, fy+fh, t["oxblood"], 5)}
  {reg_mark(fx+fw, fy+fh, t["oxblood"], 5)}

  <!-- Subtle drafting crosshair behind Saturn -->
  <line x1="{fcx}" y1="{fy+18}" x2="{fcx}" y2="{fy+fh-34}" stroke="{t["grid"]}" stroke-width="0.9" stroke-dasharray="3 4"/>
  <line x1="{fx+18}" y1="{fy+148}" x2="{fx+fw-18}" y2="{fy+148}" stroke="{t["grid"]}" stroke-width="0.9" stroke-dasharray="3 4"/>

  <!-- 24-frame Z-buffered 3D rotating ASCII Saturn -->
{chr(10).join(saturn_frames)}

  <!-- Small caption bar inside bottom of frame -->
  <line x1="{fx}" y1="{fy+fh-28}" x2="{fx+fw}" y2="{fy+fh-28}" stroke="{t["rule"]}" stroke-width="0.9"/>
  <text x="{fx+12}" y="{fy+fh-10}" font-family="{FONT_MONO}" font-size="9.8" fill="{t["graphite"]}">saturn_3d.ascii</text>
  <text x="{fx+fw-12}" y="{fy+fh-10}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.8" fill="{t["oxblood"]}">24 frames, z-buffered</text>
</svg>'''


# ---------------------------------------------------------------------------
# 2. Typeset Marquee Strip (no pills, pure ink tape)
# ---------------------------------------------------------------------------
def build_ticker_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 960, 42
    items = [
        "React", "JavaScript", "Node.js", "Express", "PostgreSQL",
        "Supabase", "Tailwind CSS", "JWT & bcrypt", "REST APIs",
        "Gemini API", "C++", "SUNDIALS CVODE", "Python", "SQL",
        "Git", "Vite", "Vercel",
    ]

    entries = []
    cur_x = 0.0
    for label in items:
        slot_w = len(label) * 7.6 + 34
        entries.append((cur_x, slot_w, label))
        cur_x += slot_w
    track_w = cur_x

    def draw_track(offset: float) -> str:
        out = []
        for x, slot_w, label in entries:
            px = x + offset
            out.append(
                f'<text x="{px+10:.1f}" y="25" font-family="{FONT_MONO}" font-size="11.5" '
                f'font-weight="600" fill="{t["ink"]}">{esc(label)}</text>'
                f'<line x1="{px+slot_w-6:.1f}" y1="14" x2="{px+slot_w-6:.1f}" y2="28" '
                f'stroke="{t["oxblood"]}" stroke-width="1"/>'
            )
        return "".join(out)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Tech stack tape">
  <defs>
    <clipPath id="tapeClip"><rect x="12" y="0" width="{w-24}" height="{h}"/></clipPath>
    <linearGradient id="tfL_{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["sheet"]}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t["sheet"]}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="tfR_{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["sheet"]}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{t["sheet"]}" stop-opacity="1"/>
    </linearGradient>
  </defs>
  <style>
    .tape {{ animation: scrollTape 30s linear infinite; }}
    @keyframes scrollTape {{
      from {{ transform: translateX(0px); }}
      to {{ transform: translateX(-{track_w:.1f}px); }}
    }}
  </style>
  <rect width="{w}" height="{h}" fill="{t["paper"]}"/>
  <rect x="12" y="3" width="{w-24}" height="{h-6}" fill="{t["sheet"]}" stroke="{t["ink"]}" stroke-width="1"/>
  <g clip-path="url(#tapeClip)">
    <g class="tape">
      {draw_track(0)}
      {draw_track(track_w)}
    </g>
    <rect x="12" y="4" width="44" height="{h-8}" fill="url(#tfL_{theme_name})"/>
    <rect x="{w-56}" y="4" width="44" height="{h-8}" fill="url(#tfR_{theme_name})"/>
  </g>
</svg>'''


# ---------------------------------------------------------------------------
# 3. Thermal-Printer Receipt (Real GitHub Stats) + Live Lissajous Plotter Margin
# ---------------------------------------------------------------------------
def polyline_length(pts: list[tuple[float, float]]) -> float:
    return sum(
        math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
        for i in range(len(pts) - 1)
    )


def build_receipt_svg(theme_name: str, stats: dict) -> str:
    t = THEMES[theme_name]
    w, h = 960, 404

    # Receipt geometry (left side) with serrated bottom edge
    rx, ry, rw, rh = 58, 28, 434, 336
    teeth = 24
    tw = rw / teeth
    serrated = f"M {rx} {ry} H {rx+rw} V {ry+rh} "
    for i in range(teeth):
        x_right = rx + rw - i * tw
        serrated += f"L {x_right - tw/2:.1f} {ry+rh+11} L {x_right - tw:.1f} {ry+rh} "
    serrated += "Z"

    # Build ASCII bar lines for real languages
    lang_lines = []
    for i, (lang, perc) in enumerate(stats["langs"]):
        filled = max(1, min(14, int(round(perc * 14 / 100.0))))
        bar = "█" * filled + "░" * (14 - filled)
        y = ry + 200 + i * 19
        lang_lines.append(
            f'<text x="{rx+26}" y="{y}" font-family="{FONT_MONO}" font-size="11" fill="{t["ink"]}" xml:space="preserve">'
            f'{esc(f"{lang:<11}")}{nbsp(" ")}{bar}{nbsp("  ")}{perc:4.1f}%</text>'
        )

    # Deterministic barcode centered cleanly across the receipt width
    pattern = [3, 1, 2, 1, 4, 2, 1, 3, 1, 2, 2, 1, 3, 2, 1, 1, 4, 1, 2, 3, 1, 2, 1, 3, 2, 1, 2, 4, 1, 2, 1, 3, 2, 1, 2, 3, 1, 2, 1]
    total_bar_w = sum(bw * 2.0 + 1.5 for bw in pattern) - 1.5
    bx = rx + (rw - total_bar_w) / 2.0
    barcode_bars = []
    cur = bx
    for idx, bw in enumerate(pattern):
        if idx % 2 == 0:
            barcode_bars.append(
                f'<rect x="{cur:.1f}" y="{ry+284}" width="{bw*2.0:.1f}" height="24" fill="{t["ink"]}"/>'
            )
        cur += bw * 2.0 + 1.5
    bar_span = total_bar_w

    # Right side: Live Ink Lissajous Harmonic Curve (3:2 phase) with EXACT arc length
    lx0, ly0, lw, lh = 556, 36, 364, 326
    lcx, lcy = lx0 + lw / 2.0, ly0 + lh / 2.0 - 12
    l_pts = []
    steps = 240
    for i in range(steps + 1):
        u = 2 * math.pi * (i / steps)
        px = lcx + 122 * math.sin(3 * u + math.pi / 4)
        py = lcy + 102 * math.sin(2 * u)
        l_pts.append((px, py))
    lissa_len = polyline_length(l_pts)
    lissajous_d = "M " + " L ".join(f"{px:.1f},{py:.1f}" for px, py in l_pts)

    # Second subtle harmonic reference curve (oxblood 4:3)
    l2_pts = []
    for i in range(steps + 1):
        u = 2 * math.pi * (i / steps)
        px = lcx + 96 * math.sin(4 * u)
        py = lcy + 78 * math.sin(3 * u + math.pi / 2)
        l2_pts.append((px, py))
    lissajous_d2 = "M " + " L ".join(f"{px:.1f},{py:.1f}" for px, py in l2_pts)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Thermal printer GitHub receipt and harmonic plotter curve">
  <defs>
{graph_paper_defs("rec_" + theme_name, t)}
  </defs>
  <style>
    .laser-scan {{ animation: scanBar 2.8s ease-in-out infinite; }}
    @keyframes scanBar {{
      0% {{ transform: translateX(0px); }}
      50% {{ transform: translateX({bar_span:.1f}px); }}
      100% {{ transform: translateX(0px); }}
    }}
  </style>

  <!-- Graph paper sheet -->
  <rect width="{w}" height="{h}" fill="{t["paper"]}"/>
  <rect width="{w}" height="{h}" fill="url(#rec_{theme_name}_lg)"/>
  <rect x="12" y="12" width="{w-24}" height="{h-24}" fill="none" stroke="{t["ink"]}" stroke-width="1"/>
  {reg_mark(12, 12, t["ink"], 6)}
  {reg_mark(w-12, 12, t["ink"], 6)}
  {reg_mark(12, h-12, t["ink"], 6)}
  {reg_mark(w-12, h-12, t["ink"], 6)}

  <!-- Thermal printer slot bar -->
  <rect x="{rx-14}" y="20" width="{rw+28}" height="12" fill="{t["ink"]}"/>
  <rect x="{rx-4}" y="26" width="{rw+8}" height="4" fill="{t["oxblood"]}"/>

  <!-- Offset neutral shadow under receipt (no colored halo) -->
  <path d="{serrated}" fill="{t["shadow"]}" transform="translate(6,6)"/>
  <!-- Paper receipt body -->
  <path d="{serrated}" fill="{t["sheet"]}" stroke="{t["ink"]}" stroke-width="1.1"/>

  <!-- Receipt Header -->
  <text x="{rx + rw/2:.1f}" y="{ry+32}" text-anchor="middle" font-family="{FONT_DISPLAY}" font-size="18" font-weight="800" letter-spacing="1.5" fill="{t["ink"]}">GITHUB RECEIPT</text>
  <text x="{rx + rw/2:.1f}" y="{ry+49}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" fill="{t["graphite"]}">@{USERNAME}  ·  synced {esc(stats["updated"])}</text>
  <text x="{rx+26}" y="{ry+66}" font-family="{FONT_MONO}" font-size="10.5" fill="{t["rule"]}">------------------------------------------------</text>

  <!-- Itemized receipt rows -->
  <text x="{rx+26}" y="{ry+86}" font-family="{FONT_MONO}" font-size="11.2" fill="{t["ink"]}">Public repositories</text>
  <text x="{rx+rw-26}" y="{ry+86}" text-anchor="end" font-family="{FONT_MONO}" font-size="11.2" font-weight="700" fill="{t["ink"]}">{stats["public_repos"]}</text>

  <text x="{rx+26}" y="{ry+106}" font-family="{FONT_MONO}" font-size="11.2" fill="{t["ink"]}">Recent public commits</text>
  <text x="{rx+rw-26}" y="{ry+106}" text-anchor="end" font-family="{FONT_MONO}" font-size="11.2" font-weight="700" fill="{t["ink"]}">{stats["recent_pushes"]}</text>

  <text x="{rx+26}" y="{ry+126}" font-family="{FONT_MONO}" font-size="11.2" fill="{t["ink"]}">Member since</text>
  <text x="{rx+rw-26}" y="{ry+126}" text-anchor="end" font-family="{FONT_MONO}" font-size="11.2" fill="{t["ink"]}">{esc(stats["joined"])}</text>

  <text x="{rx+26}" y="{ry+146}" font-family="{FONT_MONO}" font-size="11.2" fill="{t["ink"]}">Email</text>
  <text x="{rx+rw-26}" y="{ry+146}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.8" fill="{t["oxblood"]}">{REAL_EMAIL}</text>

  <text x="{rx+26}" y="{ry+162}" font-family="{FONT_MONO}" font-size="10.5" fill="{t["rule"]}">------------------------------------------------</text>
  <text x="{rx+26}" y="{ry+179}" font-family="{FONT_MONO}" font-size="9.5" fill="{t["graphite"]}">Languages by repo size (self-built only)</text>
{chr(10).join(lang_lines)}

  <!-- Barcode + moving oxblood scanner -->
  <text x="{rx+26}" y="{ry+273}" font-family="{FONT_MONO}" font-size="10.5" fill="{t["rule"]}">------------------------------------------------</text>
  {"".join(barcode_bars)}
  <g class="laser-scan">
    <line x1="{bx:.1f}" y1="{ry+281}" x2="{bx:.1f}" y2="{ry+311}" stroke="{t["oxblood"]}" stroke-width="2"/>
  </g>
  <text x="{rx + rw/2:.1f}" y="{ry+325}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" fill="{t["graphite"]}">Thank you for visiting  ·  updated daily</text>

  <!-- Right side: Sketchbook Margin with Live Harmonic Plotter -->
  <rect x="{lx0}" y="{ly0}" width="{lw}" height="{lh}" fill="none" stroke="{t["rule"]}" stroke-width="1"/>
  <line x1="{lcx}" y1="{ly0+18}" x2="{lcx}" y2="{ly0+lh-38}" stroke="{t["grid_major"]}" stroke-width="0.9"/>
  <line x1="{lx0+20}" y1="{lcy}" x2="{lx0+lw-20}" y2="{lcy}" stroke="{t["grid_major"]}" stroke-width="0.9"/>

  <!-- Faint static reference guide -->
  <path d="{lissajous_d2}" fill="none" stroke="{t["oxblood"]}" stroke-width="0.9" stroke-dasharray="2 4" opacity="0.45"/>
  <path d="{lissajous_d}" fill="none" stroke="{t["rule"]}" stroke-width="0.8" opacity="0.4"/>

  <!-- Full crisp harmonic curve + animated oxblood pen-nib gliding continuously -->
  <path d="{lissajous_d}" fill="none" stroke="{t["ink"]}" stroke-width="1.35" stroke-linejoin="round" opacity="0.88"/>
  <path d="{lissajous_d}" fill="none" stroke="{t["oxblood"]}" stroke-width="2.1" stroke-linejoin="round" stroke-dasharray="180 {lissa_len - 180:.1f}" stroke-linecap="round">
    <animate attributeName="stroke-dashoffset" from="{lissa_len:.1f}" to="0" dur="7.2s" begin="-1.6s" repeatCount="indefinite"/>
  </path>
  <g>
    <animateMotion path="{lissajous_d}" dur="7.2s" begin="-1.6s" repeatCount="indefinite"/>
    <circle r="4.8" fill="{t["sheet"]}" stroke="{t["oxblood"]}" stroke-width="1.7"/>
    <circle r="1.7" fill="{t["oxblood"]}"/>
  </g>

  <line x1="{lx0}" y1="{ly0+lh-30}" x2="{lx0+lw}" y2="{ly0+lh-30}" stroke="{t["rule"]}" stroke-width="0.9"/>
  <text x="{lx0+14}" y="{ly0+lh-11}" font-family="{FONT_MONO}" font-size="10.2" fill="{t["graphite"]}">x = sin(3t + pi/4),  y = sin(2t)</text>
  <text x="{lx0+lw-14}" y="{ly0+lh-11}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.2" fill="{t["oxblood"]}">plotter</text>
</svg>'''


# ---------------------------------------------------------------------------
# 4. Pen-Plotter Lab-Notebook Figures (2x2 Grid, real math & algorithms)
# ---------------------------------------------------------------------------
def compute_dijkstra_demo():
    cols, rows = 11, 6
    start = (0, 3)
    goal = (10, 2)
    walls = {
        (3, 1), (3, 2), (3, 3), (3, 4),
        (6, 0), (6, 1), (6, 2), (6, 3),
        (8, 2), (8, 3), (8, 4), (8, 5),
    }
    dist = {start: 0}
    parent = {}
    pq = [(0, start)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        x, y = u
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            v = (nx, ny)
            if 0 <= nx < cols and 0 <= ny < rows and v not in walls:
                nd = d + 1
                if nd < dist.get(v, 10**9):
                    dist[v] = nd
                    parent[v] = u
                    heapq.heappush(pq, (nd, v))
    path = []
    cur = goal
    while cur in parent or cur == start:
        path.append(cur)
        if cur == start:
            break
        cur = parent[cur]
    path.reverse()
    return cols, rows, start, goal, walls, dist, path


def compute_ode_curves():
    k1, k2, k3 = 0.85, 0.25, 0.55
    A, B, C = 1.0, 0.0, 0.0
    dt_step = 0.05
    pts = []
    steps = 120
    for i in range(steps + 1):
        pts.append((i / steps, A, B, C))
        def f(a, b, c):
            return (-k1 * a + k2 * b, k1 * a - (k2 + k3) * b, k3 * b)
        da1, db1, dc1 = f(A, B, C)
        da2, db2, dc2 = f(A + 0.5*dt_step*da1, B + 0.5*dt_step*db1, C + 0.5*dt_step*dc1)
        da3, db3, dc3 = f(A + 0.5*dt_step*da2, B + 0.5*dt_step*db2, C + 0.5*dt_step*dc2)
        da4, db4, dc4 = f(A + dt_step*da3, B + dt_step*db3, C + dt_step*dc3)
        A += (dt_step / 6.0) * (da1 + 2*da2 + 2*da3 + da4)
        B += (dt_step / 6.0) * (db1 + 2*db2 + 2*db3 + db4)
        C += (dt_step / 6.0) * (dc1 + 2*dc2 + 2*dc3 + dc4)
    return pts


def build_plotter_demos_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 960, 456

    # Plate dimensions (sharp hairline architectural plates, no rounded corners)
    pw, ph = 456, 204
    c1x, c1y = 24, 24
    c2x, c2y = 480, 24
    c3x, c3y = 24, 228
    c4x, c4y = 480, 228

    # Plate A: SkillSphere engraving-style orbital diagram
    sx, sy = c1x + 332, c1y + 100

    # Plate B: Pathfinding Visualizer (real Dijkstra + ink hatched walls)
    cols, rows, start, goal, walls, dist, path = compute_dijkstra_demo()
    gx0, gy0 = c2x + 178, c2y + 30
    cell, gap = 21, 2
    max_d = max(dist.values())
    cycle = 6.2
    phase = -4.2

    grid_elems = []
    for r in range(rows):
        for c in range(cols):
            px = gx0 + c * (cell + gap)
            py = gy0 + r * (cell + gap)
            pos = (c, r)
            if pos in walls:
                grid_elems.append(
                    f'<rect x="{px}" y="{py}" width="{cell}" height="{cell}" fill="{t["wall"]}"/>'
                )
            elif pos not in (start, goal):
                d = dist.get(pos, max_d)
                th = 0.05 + (d / (max_d + 1)) * 0.44
                tp = min(0.82, th + 0.04)
                ts = min(0.88, th + 0.12)
                grid_elems.append(
                    f'<rect x="{px}" y="{py}" width="{cell}" height="{cell}" fill="{t["paper"]}" stroke="{t["grid_major"]}" stroke-width="0.7">'
                    f'<animate attributeName="fill" values="{t["paper"]};{t["paper"]};{t["blue_wash2"]};{t["blue_wash"]};{t["paper"]}" '
                    f'keyTimes="0;{th:.3f};{tp:.3f};{ts:.3f};0.92" dur="{cycle}s" begin="{phase}s" repeatCount="indefinite"/>'
                    f'</rect>'
                )

    path_pts = " ".join(
        f"{gx0 + c*(cell+gap) + cell/2:.1f},{gy0 + r*(cell+gap) + cell/2:.1f}"
        for (c, r) in path
    )
    path_len = (len(path) - 1) * (cell + gap) + 12

    sg_badges = (
        f'<rect x="{gx0 + start[0]*(cell+gap)}" y="{gy0 + start[1]*(cell+gap)}" width="{cell}" height="{cell}" fill="{t["ink"]}"/>'
        f'<text x="{gx0 + start[0]*(cell+gap) + cell/2}" y="{gy0 + start[1]*(cell+gap) + 14.5}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["sheet"]}">S</text>'
        f'<rect x="{gx0 + goal[0]*(cell+gap)}" y="{gy0 + goal[1]*(cell+gap)}" width="{cell}" height="{cell}" fill="{t["oxblood"]}"/>'
        f'<text x="{gx0 + goal[0]*(cell+gap) + cell/2}" y="{gy0 + goal[1]*(cell+gap) + 14.5}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["sheet"]}">G</text>'
    )

    # Plate C: IIT Indore RK4 ODE Solver
    px0, py0, plw, plh = c3x + 188, c3y + 30, 240, 128
    ode_pts = compute_ode_curves()

    def build_path_d(species_idx: int) -> tuple[str, float]:
        coords = []
        for tau, A, B, C in ode_pts[::2]:
            val = (A, B, C)[species_idx]
            x = px0 + tau * plw
            y = py0 + plh - val * (plh - 14) - 4
            coords.append((x, y))
        return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in coords), polyline_length(coords)

    (pa, la), (pb, lb), (pc, lc) = build_path_d(0), build_path_d(1), build_path_d(2)
    ode_max_len = max(la, lb, lc)

    # Plate D: Wikipedia Rabbit Hole Graph
    nodes = [
        ("Start", c4x + 206, c4y + 98, t["ink"]),
        ("N1", c4x + 266, c4y + 56, t["graphite"]),
        ("N2", c4x + 266, c4y + 98, t["blue"]),
        ("N3", c4x + 266, c4y + 140, t["graphite"]),
        ("N4", c4x + 332, c4y + 66, t["blue"]),
        ("N5", c4x + 332, c4y + 130, t["graphite"]),
        ("End", c4x + 400, c4y + 98, t["oxblood"]),
    ]
    nmap = {n[0]: (n[1], n[2]) for n in nodes}
    fan_edges = [
        ("Start", "N1"), ("Start", "N2"), ("Start", "N3"),
        ("N2", "N4"), ("N2", "N5"), ("N1", "N4"), ("N3", "N5"),
        ("N4", "End"), ("N5", "End"),
    ]
    fan_svg = "\n".join(
        f'    <line x1="{nmap[a][0]}" y1="{nmap[a][1]}" x2="{nmap[b][0]}" y2="{nmap[b][1]}" '
        f'stroke="{t["rule"]}" stroke-width="1.1" stroke-dasharray="3 3"/>'
        for a, b in fan_edges
    )
    hop_route = (
        f'M {nmap["Start"][0]} {nmap["Start"][1]} '
        f'L {nmap["N2"][0]} {nmap["N2"][1]} '
        f'L {nmap["N4"][0]} {nmap["N4"][1]} '
        f'L {nmap["End"][0]} {nmap["End"][1]}'
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Technical sketchbook plates for four projects">
  <defs>
{graph_paper_defs("plt_" + theme_name, t)}
  </defs>
  <style>
    .ss-o1 {{ transform-origin: {sx}px {sy}px; animation: cw 7s linear infinite; animation-delay: -2s; }}
    .ss-o2 {{ transform-origin: {sx}px {sy}px; animation: ccw 12s linear infinite; animation-delay: -4.5s; }}
    .ss-m1 {{ transform-origin: {sx+68}px {sy}px; animation: cw 2.6s linear infinite; }}
    @keyframes cw {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
    @keyframes ccw {{ from {{ transform: rotate(360deg); }} to {{ transform: rotate(0deg); }} }}
    .batch-ray {{ stroke-dasharray: 5 5; animation: march 1.4s linear infinite; }}
    @keyframes march {{ from {{ stroke-dashoffset: 20; }} to {{ stroke-dashoffset: 0; }} }}
    .shortest {{ stroke-dasharray: {path_len}; stroke-dashoffset: {path_len}; animation: traceP {cycle}s ease-in-out infinite; animation-delay: {phase}s; }}
    @keyframes traceP {{
      0%, 48% {{ stroke-dashoffset: {path_len}; opacity: 0; }}
      50% {{ opacity: 1; }}
      72% {{ stroke-dashoffset: 0; opacity: 1; }}
      88% {{ stroke-dashoffset: 0; opacity: 1; }}
      94%, 100% {{ stroke-dashoffset: 0; opacity: 0; }}
    }}
    .hop-draw {{ stroke-dasharray: 240; stroke-dashoffset: 240; animation: hopT 4.4s ease-in-out infinite; animation-delay: -2.4s; }}
    @keyframes hopT {{
      0% {{ stroke-dashoffset: 240; opacity: 0.2; }}
      15% {{ opacity: 1; }}
      65% {{ stroke-dashoffset: 0; opacity: 1; }}
      88% {{ stroke-dashoffset: 0; opacity: 1; }}
      100% {{ stroke-dashoffset: 0; opacity: 0; }}
    }}
  </style>

  <!-- Sheet background -->
  <rect width="{w}" height="{h}" fill="{t["paper"]}"/>
  <rect width="{w}" height="{h}" fill="url(#plt_{theme_name}_lg)"/>

  <!-- Shared 2x2 architectural grid frame -->
  <rect x="{c1x}" y="{c1y}" width="{pw*2}" height="{ph*2}" fill="{t["sheet"]}" fill-opacity="0.72" stroke="{t["ink"]}" stroke-width="1.2"/>
  <line x1="{c2x}" y1="{c1y}" x2="{c2x}" y2="{c3y+ph}" stroke="{t["ink"]}" stroke-width="1"/>
  <line x1="{c1x}" y1="{c3y}" x2="{c2x+pw}" y2="{c3y}" stroke="{t["ink"]}" stroke-width="1"/>
  {reg_mark(c1x, c1y, t["ink"], 6)}
  {reg_mark(c2x+pw, c1y, t["ink"], 6)}
  {reg_mark(c1x, c3y+ph, t["ink"], 6)}
  {reg_mark(c2x+pw, c3y+ph, t["ink"], 6)}
  {reg_mark(c2x, c3y, t["oxblood"], 5)}

  <!-- ==================== FIG A: SKILLSPHERE ==================== -->
  <text x="{c1x+22}" y="{c1y+36}" font-family="{FONT_DISPLAY}" font-size="18" font-weight="800" fill="{t["ink"]}">SkillSphere</text>
  <text x="{c1x+22}" y="{c1y+60}" font-family="{FONT_MONO}" font-size="11" fill="{t["ink_soft"]}">Skills as orbiting moons,</text>
  <text x="{c1x+22}" y="{c1y+77}" font-family="{FONT_MONO}" font-size="11" fill="{t["ink_soft"]}">dormant-skill detection,</text>
  <text x="{c1x+22}" y="{c1y+94}" font-family="{FONT_MONO}" font-size="11" fill="{t["ink_soft"]}">JWT auth &amp; Gemini API.</text>
  <text x="{c1x+22}" y="{c1y+122}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["oxblood"]}">12 active users</text>
  <text x="{c1x+22}" y="{c1y+182}" font-family="{FONT_MONO}" font-size="10" fill="{t["graphite"]}">React / Express / Postgres</text>

  <!-- Engraved compass orbital schematic -->
  <line x1="{sx-86}" y1="{sy}" x2="{sx+86}" y2="{sy}" stroke="{t["grid_major"]}" stroke-width="0.8"/>
  <line x1="{sx}" y1="{sy-82}" x2="{sx}" y2="{sy+82}" stroke="{t["grid_major"]}" stroke-width="0.8"/>
  <circle cx="{sx}" cy="{sy}" r="38" fill="none" stroke="{t["ink_soft"]}" stroke-width="0.9"/>
  <circle cx="{sx}" cy="{sy}" r="68" fill="none" stroke="{t["graphite"]}" stroke-width="0.9" stroke-dasharray="3 4"/>
  <circle cx="{sx}" cy="{sy}" r="11" fill="{t["oxblood"]}"/>
  <circle cx="{sx}" cy="{sy}" r="14" fill="none" stroke="{t["oxblood"]}" stroke-width="1">
    <animate attributeName="r" values="12;68" dur="3.6s" begin="-1.6s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.7;0" dur="3.6s" begin="-1.6s" repeatCount="indefinite"/>
  </circle>
  <g class="ss-o1">
    <circle cx="{sx+38}" cy="{sy}" r="5.5" fill="{t["blue"]}"/>
  </g>
  <g class="ss-o2">
    <circle cx="{sx+68}" cy="{sy}" r="7" fill="{t["ink"]}"/>
    <circle cx="{sx+68}" cy="{sy}" r="13" fill="none" stroke="{t["graphite"]}" stroke-width="0.7" stroke-dasharray="2 2"/>
    <g class="ss-m1">
      <circle cx="{sx+81}" cy="{sy}" r="3" fill="{t["oxblood"]}"/>
    </g>
  </g>
  <text x="{sx}" y="{c1y+186}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" fill="{t["graphite"]}">fig. a — dormant pulse &amp; orbits</text>

  <!-- ==================== FIG B: PATHFINDING VISUALIZER ==================== -->
  <text x="{c2x+22}" y="{c2y+36}" font-family="{FONT_DISPLAY}" font-size="18" font-weight="800" fill="{t["ink"]}">Pathfinding</text>
  <text x="{c2x+22}" y="{c2y+57}" font-family="{FONT_DISPLAY}" font-size="18" font-weight="800" fill="{t["ink"]}">Visualizer</text>
  <text x="{c2x+22}" y="{c2y+84}" font-family="{FONT_MONO}" font-size="11" fill="{t["ink_soft"]}">BFS, Dijkstra and</text>
  <text x="{c2x+22}" y="{c2y+101}" font-family="{FONT_MONO}" font-size="11" fill="{t["ink_soft"]}">Bellman-Ford on</text>
  <text x="{c2x+22}" y="{c2y+118}" font-family="{FONT_MONO}" font-size="11" fill="{t["ink_soft"]}">weighted grids.</text>
  <text x="{c2x+22}" y="{c2y+182}" font-family="{FONT_MONO}" font-size="10" fill="{t["graphite"]}">C++ / SFML</text>

  {"".join(grid_elems)}
  <polyline class="shortest" points="{path_pts}" fill="none" stroke="{t["oxblood"]}" stroke-width="3.2" stroke-linejoin="miter"/>
  {sg_badges}
  <text x="{gx0 + (cols*(cell+gap)-gap)/2:.1f}" y="{c2y+186}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" fill="{t["graphite"]}">fig. b — dijkstra shortest path</text>

  <!-- ==================== FIG C: IIT INDORE ODE SOLVER ==================== -->
  <text x="{c3x+22}" y="{c3y+36}" font-family="{FONT_DISPLAY}" font-size="18" font-weight="800" fill="{t["ink"]}">IIT Indore</text>
  <text x="{c3x+22}" y="{c3y+57}" font-family="{FONT_DISPLAY}" font-size="18" font-weight="800" fill="{t["ink"]}">ODE Solver</text>
  <text x="{c3x+22}" y="{c3y+84}" font-family="{FONT_MONO}" font-size="11" fill="{t["ink_soft"]}">13-variable stiff</text>
  <text x="{c3x+22}" y="{c3y+101}" font-family="{FONT_MONO}" font-size="11" fill="{t["ink_soft"]}">catalytic network,</text>
  <text x="{c3x+22}" y="{c3y+118}" font-family="{FONT_MONO}" font-size="11" fill="{t["ink_soft"]}">~90% paper match.</text>
  <text x="{c3x+22}" y="{c3y+182}" font-family="{FONT_MONO}" font-size="10" fill="{t["graphite"]}">C++ / SUNDIALS CVODE</text>

  <!-- Plot axes (drafting notebook style) -->
  <rect x="{px0}" y="{py0}" width="{plw}" height="{plh}" fill="{t["paper"]}" stroke="{t["ink"]}" stroke-width="1"/>
  <g stroke="{t["grid_major"]}" stroke-width="0.7">
    <line x1="{px0}" y1="{py0+32}" x2="{px0+plw}" y2="{py0+32}"/>
    <line x1="{px0}" y1="{py0+64}" x2="{px0+plw}" y2="{py0+64}"/>
    <line x1="{px0}" y1="{py0+96}" x2="{px0+plw}" y2="{py0+96}"/>
    <line x1="{px0+60}" y1="{py0}" x2="{px0+60}" y2="{py0+plh}"/>
    <line x1="{px0+120}" y1="{py0}" x2="{px0+120}" y2="{py0+plh}"/>
    <line x1="{px0+180}" y1="{py0}" x2="{px0+180}" y2="{py0+plh}"/>
  </g>
  <path d="{pa}" fill="none" stroke="{t["ink"]}" stroke-width="2.1" stroke-dasharray="{la:.1f}" stroke-dashoffset="{la:.1f}">
    <animate attributeName="stroke-dashoffset" values="{la:.1f};0;0" keyTimes="0;0.62;1" dur="5.6s" begin="-3.2s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="1;1;0.2" keyTimes="0;0.88;1" dur="5.6s" begin="-3.2s" repeatCount="indefinite"/>
  </path>
  <path d="{pb}" fill="none" stroke="{t["blue"]}" stroke-width="2.1" stroke-dasharray="{lb:.1f}" stroke-dashoffset="{lb:.1f}">
    <animate attributeName="stroke-dashoffset" values="{lb:.1f};0;0" keyTimes="0;0.62;1" dur="5.6s" begin="-3.2s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="1;1;0.2" keyTimes="0;0.88;1" dur="5.6s" begin="-3.2s" repeatCount="indefinite"/>
  </path>
  <path d="{pc}" fill="none" stroke="{t["oxblood"]}" stroke-width="2.1" stroke-dasharray="{lc:.1f}" stroke-dashoffset="{lc:.1f}">
    <animate attributeName="stroke-dashoffset" values="{lc:.1f};0;0" keyTimes="0;0.62;1" dur="5.6s" begin="-3.2s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="1;1;0.2" keyTimes="0;0.88;1" dur="5.6s" begin="-3.2s" repeatCount="indefinite"/>
  </path>
  <circle r="3.4" fill="{t["sheet"]}" stroke="{t["ink"]}" stroke-width="1.5">
    <animateMotion path="{pa}" dur="5.6s" begin="-3.2s" repeatCount="indefinite" keyTimes="0;0.62;1" keyPoints="0;1;1" calcMode="linear"/>
  </circle>
  <circle r="3.4" fill="{t["sheet"]}" stroke="{t["blue"]}" stroke-width="1.5">
    <animateMotion path="{pb}" dur="5.6s" begin="-3.2s" repeatCount="indefinite" keyTimes="0;0.62;1" keyPoints="0;1;1" calcMode="linear"/>
  </circle>
  <circle r="3.4" fill="{t["sheet"]}" stroke="{t["oxblood"]}" stroke-width="1.5">
    <animateMotion path="{pc}" dur="5.6s" begin="-3.2s" repeatCount="indefinite" keyTimes="0;0.62;1" keyPoints="0;1;1" calcMode="linear"/>
  </circle>
  <text x="{px0+4}" y="{py0+plh+16}" font-family="{FONT_MONO}" font-size="9.5" fill="{t["ink"]}">— [A]</text>
  <text x="{px0+52}" y="{py0+plh+16}" font-family="{FONT_MONO}" font-size="9.5" fill="{t["blue"]}">— [B]</text>
  <text x="{px0+100}" y="{py0+plh+16}" font-family="{FONT_MONO}" font-size="9.5" fill="{t["oxblood"]}">— [C]</text>
  <text x="{px0+plw}" y="{py0+plh+16}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" fill="{t["graphite"]}">fig. c — RK4</text>

  <!-- ==================== FIG D: WIKIPEDIA RABBIT HOLE ==================== -->
  <text x="{c4x+22}" y="{c4y+36}" font-family="{FONT_DISPLAY}" font-size="18" font-weight="800" fill="{t["ink"]}">Wikipedia</text>
  <text x="{c4x+22}" y="{c4y+57}" font-family="{FONT_DISPLAY}" font-size="18" font-weight="800" fill="{t["ink"]}">Rabbit Hole</text>
  <text x="{c4x+22}" y="{c4y+84}" font-family="{FONT_MONO}" font-size="11" fill="{t["ink_soft"]}">Batched MediaWiki</text>
  <text x="{c4x+22}" y="{c4y+101}" font-family="{FONT_MONO}" font-size="11" fill="{t["ink_soft"]}">queries eliminating</text>
  <text x="{c4x+22}" y="{c4y+118}" font-family="{FONT_MONO}" font-size="11" fill="{t["ink_soft"]}">API rate limits.</text>
  <text x="{c4x+22}" y="{c4y+182}" font-family="{FONT_MONO}" font-size="10" fill="{t["graphite"]}">JavaScript / REST APIs</text>

  <rect x="{c4x+180}" y="{c4y+30}" width="248" height="128" fill="{t["paper"]}" stroke="{t["rule"]}" stroke-width="0.9"/>
{fan_svg}
  <line class="batch-ray" x1="{nmap['Start'][0]}" y1="{nmap['Start'][1]}" x2="{nmap['N1'][0]}" y2="{nmap['N1'][1]}" stroke="{t["blue"]}" stroke-width="1.2"/>
  <line class="batch-ray" x1="{nmap['Start'][0]}" y1="{nmap['Start'][1]}" x2="{nmap['N3'][0]}" y2="{nmap['N3'][1]}" stroke="{t["blue"]}" stroke-width="1.2"/>
  <path class="hop-draw" d="{hop_route}" fill="none" stroke="{t["oxblood"]}" stroke-width="2.6" stroke-linejoin="miter"/>
  <circle r="4.2" fill="{t["oxblood"]}">
    <animateMotion path="{hop_route}" dur="4.4s" begin="-2.4s" repeatCount="indefinite"/>
  </circle>
  {"".join(
      f'<circle cx="{nx}" cy="{ny}" r="{9 if lbl in ("Start","End") else 6}" fill="{t["sheet"]}" stroke="{col}" stroke-width="2"/>'
      for lbl, nx, ny, col in nodes
  )}
  <text x="{nmap['Start'][0]}" y="{nmap['Start'][1]+22}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.8" fill="{t["ink"]}">start</text>
  <text x="{nmap['End'][0]}" y="{nmap['End'][1]+22}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.8" fill="{t["oxblood"]}">target</text>
  <text x="{c4x+304}" y="{c4y+186}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" fill="{t["graphite"]}">fig. d — 1 batched call, 3 hops</text>
</svg>'''


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    stats = fetch_github_stats()
    print(f"[info] stats: {stats}")

    for theme in ("light", "dark"):
        outputs = {
            f"hero-sheet-{theme}.svg": build_hero_svg(theme),
            f"stack-strip-{theme}.svg": build_ticker_svg(theme),
            f"thermal-receipt-{theme}.svg": build_receipt_svg(theme, stats),
            f"plotter-demos-{theme}.svg": build_plotter_demos_svg(theme),
        }
        for name, content in outputs.items():
            path = ASSETS / name
            path.write_text(content, encoding="utf-8")
            print(f"[ok] {path.relative_to(ROOT)} ({len(content.encode('utf-8')):,} B)")


if __name__ == "__main__":
    main()
