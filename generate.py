"""Run python3 generate.py to rebuild both transparent profile images."""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
# Text, muted, rule, mauve, blue, teal, pink, green, peach, yellow, red.
PALETTES = {
    "mocha": "cdd6f4 a6adc8 585b70 cba6f7 89b4fa 94e2d5 f5c2e7 a6e3a1 fab387 f9e2af f38ba8",
    "latte": "4c4f69 5c5f77 bcc0cc 8839ef 1e66f5 179299 ea76cb 40a02b fe640b df8e1d d20f39",
}
GROUPS = [
    [("Status", "alive"), ("OS", "Arch Linux / FreeBSD / NixOS"),
     ("Shell", "zsh"), ("WM", "Hyprland"), ("Architecture", "Human (experimental)")],
    [("Interests", "Unix, Firmware, Open Source"), ("Projects", "Homepage, Coreboot"),
     ("AI Coprocessors", "Codex, Claude"), ("Dependencies", "Music, Curiosity")],
    [("Build Status", "Work in progress"), ("Telemetry", "Disabled")],
]

# Draw the glyphs on a 12 x 20 grid so font substitution cannot break the logo.
GLYPHS = {
    "█": "h12v20h-12Z",
    "═": "m0 7h12v2H0Zm0 5h12v2H0Z",
    "║": "m3 0h2v20H3Zm5 0h2v20H8Z",
    "╗": "m0 7h10v13H8V9H0Zm0 5h5v8H3V14H0Z",
    "╔": "m12 7H3v13h2V9h7Zm0 5H8v8h2v-6h2Z",
    "╚": "m3 0v14h9v-2H5V0Zm5 0v9h4V7h-2V0Z",
    "╝": "m10 0v14H0v-2h8V0ZM5 0v9H0V7h3V0Z",
}


def logo():
    lines = (ROOT / "ascii.txt").read_text(encoding="utf-8").splitlines()
    if len(lines) != 6 or any(len(line) != 46 for line in lines):
        raise ValueError("Expected six rows of 46 characters in ascii.txt")
    cells = []
    for y, line in enumerate(lines):
        for x, char in enumerate(line):
            if char != " ":
                cells.append(f'<path transform="translate({12*x} {20*y})" d="M0 0{GLYPHS[char]}"/>')
    return '\n'.join(cells)


def gradient(colors):
    # One period spans the entire word. Each stop starts one phase ahead.
    frames = []
    stops = []
    for i, color in enumerate(colors + colors[:1]):
        frames.append(f'{i*100//len(colors)}% {{ stop-color: {color} }}')
        stops.append(f'<stop offset="{i/len(colors)}" stop-color="{color}" '
                     f'style="animation-delay: {-10*i/len(colors)}s"/>')
    return f"""<defs>
<style>
@keyframes flow {{ {' '.join(frames)} }}
@media (prefers-reduced-motion: no-preference) {{
  stop {{ animation-name: flow; animation-duration: 10s;
         animation-iteration-count: infinite; animation-timing-function: linear }}
}}
</style>
<linearGradient id="wave" gradientUnits="userSpaceOnUse" x2="552">
{''.join(stops)}
</linearGradient>
</defs>"""


def label(x, y, value, color, bold=False):
    weight = 700 if bold else 400
    return f'<text x="{x}" y="{y}" fill="{color}" font-weight="{weight}">{escape(value)}</text>'


def render(theme):
    colors = ['#' + code for code in PALETTES[theme].split()]
    text, muted, rule, mauve, blue, teal, pink, green, peach, yellow, red = colors
    accent = teal if theme == "mocha" else text
    wave = [mauve, blue, teal, blue, pink] if theme == "mocha" else [mauve, blue, text, blue, red]
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 624 676" '
        'width="624" height="676" font-family="monospace" font-size="20">',
        '<title>Xinoxi — fastfetch</title>', gradient(wave),
        label(36, 28, "~", blue, True), f'<path d="M64 15l6 7-6 7" fill="none" stroke="{mauve}" stroke-width="3"/>',
        label(90, 28, "fastfetch", text),
        '<g transform="translate(36 52)">',
        '<clipPath id="word">' + logo() + '</clipPath>',
        '<rect width="552" height="120" fill="url(#wave)" clip-path="url(#word)"/></g>',
        f'<path d="M48 209V184m-8 8 8-8 8 8" stroke="{mauve}" stroke-width="2.5" fill="none"/>',
        label(72, 208, "Hostname", mauve, True), label(190, 208, "Xinoxi", text),
        f'<path d="M292 201H588" stroke="{rule}" stroke-width="2" stroke-dasharray="7 6"/>',
    ]
    y = 248
    for group, color in zip(GROUPS, [blue, mauve, accent]):
        for key, value in group:
            parts.extend([label(36, y, key, color, True), label(224, y, ":", muted),
                          label(246, y, value, text)])
            y += 31
        y += 12
    for i, color in enumerate([muted, red, peach, yellow, green, teal, blue, mauve]):
        parts.append(f'<rect x="{36+i*69}" y="{y}" width="69" height="23" fill="{color}"/>')
    return '\n'.join(parts + ['</svg>', ''])


if __name__ == "__main__":
    for theme in PALETTES:
        (ROOT / "assets" / f"{theme}.svg").write_text(render(theme), encoding="utf-8")
