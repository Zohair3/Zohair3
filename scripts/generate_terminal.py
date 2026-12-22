#!/usr/bin/env python3
"""Generate terminal.svg for the Zohair3 GitHub profile README.

The ASCII portrait in assets/luffy_ascii.txt was converted from QuickDuck's
free personal-use Luffy line art (luffy_close_up_straw_hat_smile).
"""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASCII_FILE = ROOT / "assets" / "luffy_ascii.txt"
OUT_FILE = ROOT / "terminal.svg"

WIDTH = 1160
HEIGHT = 640

BG_TOP = "#0b111b"
BG_BOTTOM = "#080c14"
BORDER = "#253247"
CREAM = "#f2e8d5"
GREEN = "#7ee787"
AMBER = "#ffa657"
CYAN = "#9cdcfe"
WHITE = "#f0f6fc"
DIM = "#4b5d73"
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
    ("Live", "signal-leaderboard.vercel.app"),
]

STAT_FIELDS = [
    ("Repos", "3 (2 public)"),
    ("Contributions", "17 this year"),
    ("Featured", "Signal Leaderboard"),
]

DOT_COLUMN = 36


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


def main():
    art_lines = [line.rstrip() for line in ASCII_FILE.read_text(encoding="utf-8").splitlines()]
    while art_lines and not art_lines[0]:
        art_lines.pop(0)
    while art_lines and not art_lines[-1]:
        art_lines.pop()

    art_size = 11.5
    art_leading = 11.8
    art_spans = []
    for i, line in enumerate(art_lines):
        dy = "0" if i == 0 else f"{art_leading:.2f}"
        art_spans.append(
            f'<tspan x="54" dy="{dy}">{escape(line)}</tspan>'
        )

    rows = []
    panel_x = 484

    def text_line(y, parts, size=13.5, anchor=None):
        anchor_attr = f' text-anchor="{anchor}"' if anchor else ""
        rows.append(
            f'<text x="{panel_x}" y="{y}" class="mono" font-size="{size}" '
            f'xml:space="preserve"{anchor_attr}>{spans(parts)}</text>'
        )

    # Header
    rows.append(
        f'<text x="{panel_x}" y="66" class="mono" font-size="19" font-weight="700" '
        f'xml:space="preserve"><tspan fill="{GREEN}">zohair3@github</tspan>'
        f'<tspan fill="{DIM}">  ~/singularity</tspan></text>'
    )
    text_line(89, [("-" * 54, DARK_DIM)], size=13)

    y = 118
    lh = 23.5
    for label, value in PROFILE_FIELDS:
        text_line(y, field_parts(label, value))
        y += lh

    y += 12
    text_line(y, section_parts("Contact"), size=13.5)
    y += lh
    for label, value in CONTACT_FIELDS:
        text_line(y, field_parts(label, value))
        y += lh

    y += 12
    text_line(y, section_parts("GitHub Stats"), size=13.5)
    y += lh
    for i, (label, value) in enumerate(STAT_FIELDS):
        color = GREEN if label in ("Contributions", "Featured") else CYAN
        text_line(y, field_parts(label, value, color))
        y += lh

    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">
  <title id="title">KlockSmith terminal profile</title>
  <desc id="desc">Dark terminal card with an ASCII portrait of Luffy in a straw hat and profile details for Zohair3, also known as KlockSmith.</desc>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{BG_TOP}"/>
      <stop offset="1" stop-color="{BG_BOTTOM}"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.26" cy="0.46" r="0.55">
      <stop offset="0" stop-color="#2b4a73" stop-opacity="0.20"/>
      <stop offset="1" stop-color="#2b4a73" stop-opacity="0"/>
    </radialGradient>
    <style>
      .mono {{ font-family: 'Cascadia Mono', 'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', 'Courier New', monospace; }}
    </style>
  </defs>

  <rect x="8" y="8" width="1144" height="624" rx="24" fill="url(#bg)" stroke="{BORDER}" stroke-width="1.5"/>
  <rect x="8" y="8" width="1144" height="624" rx="24" fill="url(#glow)"/>
  <rect x="9.5" y="9.5" width="1141" height="621" rx="22.5" fill="none" stroke="#ffffff" stroke-opacity="0.04"/>

  <text x="54" y="58" class="mono" font-size="{art_size}" fill="{CREAM}" xml:space="preserve" aria-label="ASCII art portrait of Luffy">{''.join(art_spans)}</text>

  {''.join(rows)}

  <text x="1096" y="606" class="mono" font-size="11" fill="{DIM}" text-anchor="end" xml:space="preserve">fetch --profile=zohair3</text>
</svg>
'''
    OUT_FILE.write_text(svg, encoding="utf-8")
    print(f"wrote {OUT_FILE} ({len(svg)} bytes, {len(art_lines)} art rows)")


if __name__ == "__main__":
    main()
