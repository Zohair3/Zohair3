#!/usr/bin/env python3
"""Generate terminal.svg and footer.svg for the Zohair3 GitHub profile README.

The portrait is a 64x32 Braille dot matrix converted from Zohair3's GitHub
avatar (Luffy), with one RGB color per cell sampled and tone-mapped from the
same image. Cells are drawn as SVG dots so the art does not depend on a
Braille font. Text uses the embedded Departure Mono pixel font (MIT) on a
dark terminal palette with subtle CRT scanlines, with no gradients, glow, or
rounded window chrome.

To refresh the card: edit PROFILE_FIELDS / CONTACT_FIELDS / STAT_FIELDS /
BIO_* below, run `python scripts/generate_terminal.py`, then commit and push.
"""
import base64
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASCII_FILE = ROOT / "assets" / "luffy_ascii.txt"
COLOR_FILE = ROOT / "assets" / "luffy_colors.txt"
FONT_FILE = ROOT / "assets" / "DepartureMono-Regular.woff2"
OUT_FILE = ROOT / "terminal.svg"
FOOTER_FILE = ROOT / "footer.svg"

WIDTH = 1160
HEIGHT = 650
FOOTER_HEIGHT = 146

BG = "#0d1117"
TITLE_BG = "#161b22"
BORDER = "#30363d"
TITLE_FG = "#8b949e"
DIM = "#6e7681"
DOTS = "#30363d"
HEADING = "#79c0ff"
LABEL = "#ffa657"
VALUE = "#e6edf3"
GREEN = "#7ee787"
BLUE = "#79c0ff"
YELLOW = "#ffd479"
WHITE = "#f0f6fc"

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

BIO_HIGHLIGHT = "Fully AI pilled."
BIO_REST = " Building cool & useful things: tools, apps, and AI benchmarking research."

DOT_COLUMN = 32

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
    return "".join(f'<tspan fill="{color}">{escape(text)}</tspan>' for text, color in parts)


def field_parts(label, value, value_color=VALUE):
    lab = f"{label}:"
    dots = "." * max(4, DOT_COLUMN - len(lab))
    return [
        (lab, LABEL),
        (" " + dots + " ", DOTS),
        (value, value_color),
    ]


def section_parts(title):
    return [(title, HEADING), (" " + "-" * 10, DOTS)]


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
    font_b64 = base64.b64encode(FONT_FILE.read_bytes()).decode("ascii")

    rows = []
    panel_x = 484

    def text_line(y, parts, size=15):
        rows.append(
            f'<text x="{panel_x}" y="{y}" class="mono" font-size="{size}" '
            f'xml:space="preserve">{spans(parts)}</text>'
        )

    # Shell prompt line at top of fetch panel
    text_line(82, [
        ("zohair3@github", GREEN),
        (" ~ ", BLUE),
        ("$ ", YELLOW),
        ("neofetch", WHITE),
    ], size=22)
    text_line(104, [("-" * 54, DOTS)])

    y = 134
    lh = 23.5
    for label, value in PROFILE_FIELDS:
        text_line(y, field_parts(label, value))
        y += lh

    y += 14
    text_line(y, section_parts("Contact"))
    y += lh
    for label, value in CONTACT_FIELDS:
        text_line(y, field_parts(label, value))
        y += lh

    y += 14
    text_line(y, section_parts("GitHub Stats"))
    y += lh
    for label, value in STAT_FIELDS:
        color = GREEN if label in ("Contributions", "Status") else VALUE
        text_line(y, field_parts(label, value, color))
        y += lh

    # Bottom shell prompt with a static block cursor
    text_line(612, [
        ("zohair3@github", GREEN),
        (" ~ ", BLUE),
        ("$ ", YELLOW),
        ("█", WHITE),
    ], size=22)

    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">
  <title id="title">KlockSmith terminal profile</title>
  <desc id="desc">Dark terminal window with subtle CRT scanlines and a full-color dot-matrix portrait of Luffy in a straw hat, converted from Zohair3's GitHub avatar, plus terminal profile details for Zohair3, also known as KlockSmith.</desc>
  <defs>
    <style>
      @font-face {{ font-family: 'Departure Mono'; src: url(data:font/woff2;base64,{font_b64}) format('woff2'); }}
      .mono {{ font-family: 'Departure Mono', 'Cascadia Mono', Consolas, monospace; }}
    </style>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#000000" opacity="0.18"/>
    </pattern>
  </defs>
  <rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>
  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" fill="none" stroke="{BORDER}" stroke-width="1"/>
  <rect x="1" y="1" width="{WIDTH - 2}" height="33" fill="{TITLE_BG}"/>
  <line x1="1" y1="34" x2="{WIDTH - 1}" y2="34" stroke="{BORDER}" stroke-width="1"/>
  <text x="20" y="23" class="mono" font-size="16" fill="{TITLE_FG}">zohair3@github: ~/singularity</text>
  <text x="1140" y="23" text-anchor="end" class="mono" font-size="16" fill="{DIM}">80×24</text>
  {art}
  {''.join(rows)}
  <rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" fill="url(#scan)"/>
</svg>
'''
    OUT_FILE.write_text(svg, encoding="utf-8")
    print(f"wrote {OUT_FILE} ({len(svg)} bytes, {art_row_count} art rows)")

    footer_prompt = spans([
        ("zohair3@github", GREEN),
        (" ~ ", BLUE),
        ("$ ", YELLOW),
    ])
    bio_desc = escape(BIO_HIGHLIGHT + BIO_REST)
    footer_svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{FOOTER_HEIGHT}" viewBox="0 0 {WIDTH} {FOOTER_HEIGHT}" role="img" aria-labelledby="title desc">
  <title id="title">KlockSmith terminal footer</title>
  <desc id="desc">Terminal prompt footer: {bio_desc}</desc>
  <defs>
    <style>
      @font-face {{ font-family: 'Departure Mono'; src: url(data:font/woff2;base64,{font_b64}) format('woff2'); }}
      .mono {{ font-family: 'Departure Mono', 'Cascadia Mono', Consolas, monospace; }}
      .cursor {{ animation: blink 1.1s steps(2, start) infinite; }}
      @keyframes blink {{ to {{ visibility: hidden; }} }}
      @media (prefers-reduced-motion: reduce) {{ .cursor {{ animation: none; }} }}
    </style>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#000000" opacity="0.18"/>
    </pattern>
  </defs>
  <rect x="0" y="0" width="{WIDTH}" height="{FOOTER_HEIGHT}" fill="{BG}"/>
  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{FOOTER_HEIGHT - 1}" fill="none" stroke="{BORDER}" stroke-width="1"/>
  <text x="26" y="36" class="mono" font-size="18" xml:space="preserve">{footer_prompt}{spans([("cat about.txt", WHITE)])}</text>
  <text x="26" y="80" class="mono" font-size="18" xml:space="preserve">{spans([(BIO_HIGHLIGHT, YELLOW), (BIO_REST, VALUE)])}</text>
  <text x="26" y="126" class="mono" font-size="18" xml:space="preserve">{footer_prompt}<tspan class="cursor" fill="{WHITE}">█</tspan></text>
  <text x="1140" y="126" text-anchor="end" class="mono" font-size="15" fill="{DIM}"># links below</text>
  <rect x="0" y="0" width="{WIDTH}" height="{FOOTER_HEIGHT}" fill="url(#scan)"/>
</svg>
'''
    FOOTER_FILE.write_text(footer_svg, encoding="utf-8")
    print(f"wrote {FOOTER_FILE} ({len(footer_svg)} bytes)")


if __name__ == "__main__":
    main()
