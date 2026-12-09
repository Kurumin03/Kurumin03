"""Shared palette and drawing helpers for the profile cards.

The colours come from the Solaine Studio logo: warm paper, sun gold and
navy ink, with a few storybook accents.
"""
from xml.sax.saxutils import escape

PAPER = "#fbf1dc"
PAPER_DEEP = "#f3e2bd"
SUN = "#f2b935"
SUN_DEEP = "#e0952b"
INK = "#2b2d5c"
INK_SOFT = "#4b4e85"
NIGHT = "#1d1f3f"
WOOD = "#f0c46a"
WOOD_GRAIN = "#dca64c"
BROWN = "#7a4a2a"
BROWN_DARK = "#5a3320"
RED = "#d9483b"
FOREST = "#5e7b5a"
GINGER = "#e8893a"
GINGER_DARK = "#b8621f"
SKY = "#f8e6b8"

SERIF = "Georgia, 'Iowan Old Style', 'Palatino Linotype', 'Book Antiqua', serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"


def esc(text):
    return escape(str(text), {'"': "&quot;"})


def clip(text, limit):
    text = str(text)
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def wrap(text, limit):
    """Greedy word wrap by character count."""
    lines, line = [], ""
    for word in text.split():
        if line and len(line) + 1 + len(word) > limit:
            lines.append(line)
            line = word
        else:
            line = (line + " " + word).strip()
    if line:
        lines.append(line)
    return lines


def svg(width, height, body, title, style=""):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        'width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="%s">'
        "<title>%s</title><style>%s</style>%s</svg>"
        % (width, height, width, height, esc(title), esc(title), style, body)
    )


def window(x, y, w, h, fill=PAPER, border=INK, inner=SUN, r=10):
    """An RPG dialogue window: thick ink border, thin gold inner line, pixel corner studs."""
    out = (
        '<rect x="%g" y="%g" width="%g" height="%g" rx="%g" fill="%s" stroke="%s" stroke-width="4"/>'
        % (x + 2, y + 2, w - 4, h - 4, r, fill, border)
    )
    out += (
        '<rect x="%g" y="%g" width="%g" height="%g" rx="%g" fill="none" stroke="%s" stroke-width="2"/>'
        % (x + 9, y + 9, w - 18, h - 18, max(r - 5, 2), inner)
    )
    for cx, cy in ((x + 9, y + 9), (x + w - 15, y + 9), (x + 9, y + h - 15), (x + w - 15, y + h - 15)):
        out += '<rect x="%g" y="%g" width="6" height="6" fill="%s"/>' % (cx, cy, border)
    return out


def sprite(rows, x, y, scale, palette):
    """Pixel sprite from strings; each character maps to a colour in palette ('.' is empty)."""
    out = []
    for ry, row in enumerate(rows):
        rx = 0
        while rx < len(row):
            ch = row[rx]
            if ch == "." or ch not in palette:
                rx += 1
                continue
            end = rx
            while end < len(row) and row[end] == ch:
                end += 1
            out.append(
                '<rect x="%g" y="%g" width="%g" height="%g" fill="%s"/>'
                % (x + rx * scale, y + ry * scale, (end - rx) * scale, scale, palette[ch])
            )
            rx = end
    return "".join(out)


# A ginger cat facing right. Two leg frames make a walk cycle.
CAT_BODY = [
    "..........o..o.",
    "..........oooo.",
    "o.........oeoeo",
    "o.........ooooo",
    ".oooosoosooonp.",
    "..ooosoosoooo..",
    "..oooooooooo...",
]
CAT_LEGS_A = ["..o.o....o.o...", "..d.d....d.d..."]
CAT_LEGS_B = ["...o.o..o.o....", "...d.d..d.d...."]
CAT_PALETTE = {"o": GINGER, "s": GINGER_DARK, "e": INK, "n": INK, "p": "#f4a7a0", "d": GINGER_DARK}

BOX = [
    "bbbbbbbbbbbb",
    "BbbbbbbbbbbB",
    "BBBBBBBBBBBB",
    "BkkkkkkkkkkB",
    "BkkkkttkkkkB",
    "BkkkkkkkkkkB",
    "BkkkkkkkkkkB",
    "BBBBBBBBBBBB",
]
BOX_PALETTE = {"b": "#d9a466", "B": BROWN, "k": "#c98d4e", "t": "#e9c9a0"}


def cat(x, y, scale, walking=True):
    body = sprite(CAT_BODY, x, y, scale, CAT_PALETTE)
    if not walking:
        return body + sprite(CAT_LEGS_A, x, y + 7 * scale, scale, CAT_PALETTE)
    return (
        body
        + '<g class="legA">%s</g>' % sprite(CAT_LEGS_A, x, y + 7 * scale, scale, CAT_PALETTE)
        + '<g class="legB">%s</g>' % sprite(CAT_LEGS_B, x, y + 7 * scale, scale, CAT_PALETTE)
    )


WALK_CSS = (
    ".legA{animation:legA .5s steps(1,end) infinite}"
    ".legB{animation:legB .5s steps(1,end) infinite}"
    "@keyframes legA{0%{opacity:1}50%{opacity:0}}"
    "@keyframes legB{0%{opacity:0}50%{opacity:1}}"
)


def chip(x, y, text, fill=INK, color=PAPER, size=11):
    w = len(text) * size * 0.62 + 16
    return (
        '<rect x="%g" y="%g" width="%g" height="%g" rx="4" fill="%s"/>'
        '<text x="%g" y="%g" font-family="%s" font-size="%g" font-weight="700" fill="%s">%s</text>'
        % (x, y, w, size + 10, fill, x + 8, y + size + 4, MONO, size, color, esc(text))
    ), w
