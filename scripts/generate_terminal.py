#!/usr/bin/env python3
"""Generate terminal.svg for the Zohair3 GitHub profile README.

The portrait is a 64x32 Braille dot matrix converted from Zohair3's GitHub
avatar (Luffy), with one RGB color per cell sampled from the same image.
Cells are drawn as SVG dots so the art does not depend on a Braille font.

To refresh the card: edit PROFILE_FIELDS / CONTACT_FIELDS / STAT_FIELDS below,
run `python scripts/generate_terminal.py`, then commit and push this repo.
"""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASCII_FILE = ROOT / "assets" / "luffy_ascii.txt"
COLOR_FILE = ROOT / "assets" / "luffy_colors.txt"
OUT_FILE = ROOT / "terminal.svg"

WIDTH = 1160
HEIGHT = 650

BG_TOP = "#0b111b"
BG_BOTTOM = "#070b12"
BORDER = "#253247"
GOLD = "#ffd479"
CREAM = "#f4e6d0"
GREEN = "#7ee787"
AMBER = "#ffa657"
CYAN = "#9cdcfe"
WHITE = "#f0f6fc"
DIM = "#52647a"
DARK_DIM = "#334155"

PROFILE_FIELDS = [
    ("OS", "Windows 11 · Android"),
    ("Host", "Zohair3 / KlockSmith"),
    ("Joined", "2024-09-13"),
    ("Location", "Singularity"),
    ("Company", "Unemployed Ofc"),
    ("Kernel", "Fully AI pilled"),
    ("IDE", "OpenCode · VS Code"),
    ("Languages.Code", "TypeScript · Python · JavaScript"),
    ("Languages.Human", "English"),
    ("Focus", "AI evals · tools · apps"),
    ("Hobbies", "Building cool things · LLMs · gaming"),
]

CONTACT_FIELDS = [
    ("X", "x.com/KlockSmith009"),
    ("GitHub", "github.com/Zohair3"),
]

STAT_FIELDS = [
    ("Repos", "3 (2 public)"),
    ("Contributions", "20 this year"),
    ("Status", "building cool things"),
    ("Signal", "154 models · v1.1.0"),
]

DOT_COLUMN = 36

# Portrait placement in the card, and the Braille dot positions per cell.
ART_X = 26
ART_Y = 134
ART_SIZE = 432
DOT_RADIUS = 0.36  # fraction of dot spacing
DOT_BITS = (
    (0x01, 0, 0), (0x02, 0, 1), (0x04, 0, 2), (0x40, 0, 3),
    (0x08, 1, 0), (0x10, 1, 1), (0x20, 1, 2), (0x80, 1, 3),
)


def spans(parts):
    out = []
    for text, color, *rest in parts:
        weight = f' font-weight="{rest[0]}"' if rest else ""
        out.append(f'<tspan fill="{color}"{weight}>{escape(text)}</tspan>')
    return "".join(out)


def field_parts(label, value, value_color=CYAN):
    lab = f"{label}:"
    dots = "." * max(4, DOT_COLUMN - len(lab))
    return [
        (lab, AMBER),
        (" " + dots + " ", DARK_DIM),
        (value, value_color),
    ]


def section_parts(title):
    return [(title, WHITE, "600"), (" " + "-" * 10, DARK_DIM)]


def build_art():
    art_lines = ASCII_FILE.read_text(encoding="utf-8").splitlines()
    color_lines = COLOR_FILE.read_text(encoding="utf-8").splitlines()
    if not art_lines or len(art_lines) != len(color_lines):
        raise ValueError("portrait and color map must have the same row count")
    rows = len(art_lines)
    cols = len(art_lines[0])
    if rows * 2 != cols:
        raise ValueError("portrait must be 2:1 cells for a square dot grid")
    spacing = ART_SIZE / (cols * 2)
    dots = {}
    for r, (line, colors) in enumerate(zip(art_lines, color_lines)):
        palette = colors.split()
        if len(line) != cols or len(palette) != cols:
            raise ValueError(f"portrait row {r + 1} has the wrong width")
        for c, (char, color) in enumerate(zip(line, palette)):
            bits = ord(char) - 0x2800
            if not 0 <= bits <= 0xFF:
                raise ValueError(f"expected Braille cells, got {char!r}")
            if len(color) != 7 or not color.startswith("#"):
                raise ValueError(f"expected #rrggbb color, got {color!r}")
            for bit, dc, dr in DOT_BITS:
                if bits & bit:
                    x = ART_X + (c * 2 + dc + 0.5) * spacing
                    y = ART_Y + (r * 4 + dr + 0.5) * spacing
                    dots.setdefault(color, []).append(f"M{x:.1f} {y:.1f}h.01")
    paths = [
        f'<path d="{"".join(dots[color])}" stroke="{color}"/>'
        for color in sorted(dots)
    ]
    art = (
        f'<g fill="none" stroke-width="{2 * spacing * DOT_RADIUS:.2f}" '
        'stroke-linecap="round">\n      '
        + "\n      ".join(paths)
        + "\n    </g>"
    )
    return art, rows


def main():
    art, art_row_count = build_art()

    rows = []
    panel_x = 484

    def text_line(y, parts, size=13.5, weight=None):
        weight_attr = f' font-weight="{weight}"' if weight else ""
        rows.append(
            f'<text x="{panel_x}" y="{y}" class="mono" font-size="{size}" '
            f'xml:space="preserve"{weight_attr}>{spans(parts)}</text>'
        )

    # Shell prompt line at top of fetch panel
    text_line(82, [
        ("zohair3@github", GREEN, "600"),
        (" ~ ", DIM),
        ("$ ", GOLD, "600"),
        ("neofetch", CYAN),
    ], size=15.5)
    text_line(104, [("-" * 54, DARK_DIM)], size=13)

    y = 134
    lh = 23.5
    for label, value in PROFILE_FIELDS:
        text_line(y, field_parts(label, value))
        y += lh

    y += 14
    text_line(y, section_parts("Contact"), size=13.5)
    y += lh
    for label, value in CONTACT_FIELDS:
        text_line(y, field_parts(label, value))
        y += lh

    y += 14
    text_line(y, section_parts("GitHub Stats"), size=13.5)
    y += lh
    for i, (label, value) in enumerate(STAT_FIELDS):
        color = GREEN if label in ("Contributions", "Status") else CYAN
        text_line(y, field_parts(label, value, color))
        y += lh

    # Bottom shell prompt with a static block cursor
    text_line(612, [
        ("zohair3@github", GREEN, "600"),
        (" ~ ", DIM),
        ("$ ", GOLD, "600"),
        ("█", CREAM),
    ], size=14.5)

    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">
  <title id="title">KlockSmith terminal profile</title>
  <desc id="desc">Dark terminal window with a full-color dot-matrix portrait of Luffy in a straw hat, converted from Zohair3's GitHub avatar, and terminal profile details for Zohair3, also known as KlockSmith.</desc>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{BG_TOP}"/>
      <stop offset="1" stop-color="{BG_BOTTOM}"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.25" cy="0.47" r="0.55">
      <stop offset="0" stop-color="#31517d" stop-opacity="0.22"/>
      <stop offset="1" stop-color="#31517d" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="cardClip">
      <rect x="8" y="8" width="1144" height="634" rx="22"/>
    </clipPath>
    <style>
      .mono {{ font-family: 'Cascadia Mono', 'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', 'Courier New', monospace; }}
    </style>
  </defs>

  <rect x="8" y="8" width="1144" height="634" rx="22" fill="url(#bg)"/>
  <g clip-path="url(#cardClip)">
    <rect x="8" y="8" width="1144" height="634" fill="url(#glow)"/>
    <rect x="8" y="8" width="1144" height="42" fill="#0e1521"/>
    <line x1="8" y1="50" x2="1152" y2="50" stroke="#1e2c3f" stroke-width="1"/>
    <circle cx="34" cy="29" r="5.5" fill="#ff5f57"/>
    <circle cx="54" cy="29" r="5.5" fill="#febc2e"/>
    <circle cx="74" cy="29" r="5.5" fill="#28c840"/>
    <text x="580" y="34" text-anchor="middle" class="mono" font-size="12" fill="#8b9bb0">zohair3@github — zsh — ~/singularity</text>
    <text x="1116" y="34" text-anchor="end" class="mono" font-size="12" fill="{DIM}">80×24</text>

    {art}
    {''.join(rows)}
  </g>
  <rect x="8" y="8" width="1144" height="634" rx="22" fill="none" stroke="{BORDER}" stroke-width="1.5"/>
  <rect x="9.5" y="9.5" width="1141" height="631" rx="20.5" fill="none" stroke="#ffffff" stroke-opacity="0.04"/>
</svg>
'''
    OUT_FILE.write_text(svg, encoding="utf-8")
    print(f"wrote {OUT_FILE} ({len(svg)} bytes, {art_row_count} art rows)")


if __name__ == "__main__":
    main()
