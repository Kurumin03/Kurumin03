"""Render the hand-drawn SVGs that don't change: banner, headers, quest cards, buttons.

Run from the repo root:  python scripts/render_static.py
"""
import base64
import io
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from art import (  # noqa: E402
    BOX, BOX_PALETTE, BROWN, FOREST, GINGER, INK, INK_SOFT, MONO, NIGHT, PAPER, PAPER_DEEP,
    RED, SERIF, SKY, SUN, SUN_DEEP, WALK_CSS, cat, chip, esc, sprite, svg, window, wrap,
)
from pixelfont import measure, text_path  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")
LOGO_SRC = os.path.join(ROOT, "assets", "src", "solaine-logo.webp")
PAWSTEP_SRC = os.path.join(ROOT, "assets", "src", "pawstep-keyart.jpg")
CELESTIAL_SRC = os.path.join(ROOT, "assets", "src", "celestial-keyart.jpg")


def save(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
        fh.write(content)
    print("wrote assets/%s (%.1f KB)" % (name, len(content.encode()) / 1024))


def sparkle(x, y, r, fill, cls="tw"):
    return (
        '<path class="%s" d="M%g %gQ%g %g %g %gQ%g %g %g %gQ%g %g %g %gQ%g %g %g %gz" fill="%s"/>'
        % (cls, x, y - r, x + r * .18, y - r * .18, x + r, y, x + r * .18, y + r * .18, x, y + r,
           x - r * .18, y + r * .18, x - r, y, x - r * .18, y - r * .18, x, y - r, fill)
    )


def sun(cx, cy, r, ray_len=34, gap=14, rays=8):
    out = '<g class="rays">'
    for i in range(rays):
        a = 360.0 / rays * i
        d0, d1 = r + gap, r + gap + ray_len
        out += (
            '<path d="M%g %gQ%g %g %g %gQ%g %g %g %gz" fill="%s" transform="rotate(%g %g %g)"/>'
            % (cx, cy - d1, cx + 3.2, cy - (d0 + d1) / 2, cx, cy - d0,
               cx - 3.2, cy - (d0 + d1) / 2, cx, cy - d1, SUN_DEEP, a, cx, cy)
        )
    out += "</g>"
    out += '<circle cx="%g" cy="%g" r="%g" fill="url(#sunfill)" stroke="%s" stroke-width="2"/>' % (
        cx, cy, r, SUN_DEEP)
    return out


def cottage(x, y, s=1.0):
    """Small cottage with a lit window, sitting with its floor at y."""
    def p(px, py):
        return "%g %g" % (x + px * s, y + py * s)
    out = '<rect x="%g" y="%g" width="%g" height="%g" fill="#e8d3a8" stroke="%s" stroke-width="1.5"/>' % (
        x, y - 26 * s, 40 * s, 26 * s, BROWN)
    out += '<path d="M%sL%sL%sz" fill="%s"/>' % (p(-5, -24), p(20, -44), p(45, -24), INK)
    out += '<rect x="%g" y="%g" width="%g" height="%g" fill="%s"/>' % (x + 28 * s, y - 48 * s, 6 * s, 12 * s, BROWN)
    out += '<rect class="glow" x="%g" y="%g" width="%g" height="%g" rx="%g" fill="%s"/>' % (
        x + 23 * s, y - 19 * s, 10 * s, 10 * s, 4 * s, SUN)
    out += '<rect x="%g" y="%g" width="%g" height="%g" rx="%g" fill="%s"/>' % (
        x + 7 * s, y - 16 * s, 8 * s, 16 * s, 4 * s, BROWN)
    out += '<path class="smoke" d="M%gC%s %s %sS%s %s" fill="none" stroke="#bda98a" stroke-width="2" stroke-linecap="round"/>' % (
        x + 31 * s, "%g" % (y - 52 * s), p(37, -58), p(29, -64), p(35, -76), p(30, -82))
    return out


def tree(x, y, h, fill=FOREST):
    return '<path d="M%g %gL%g %gL%g %gL%g %gL%g %gz" fill="%s"/>' % (
        x, y - h, x + h * .3, y - h * .35, x + h * .18, y - h * .35, x + h * .32, y, x - h * .32, y, fill
    ) + '<path d="M%g %gL%g %gL%g %gz" fill="%s"/>' % (x - h * .18, y - h * .35, x, y - h * .8, x + h * .18, y - h * .35, fill)


# ---------------------------------------------------------------- banner

def banner():
    W, H = 840, 290
    ground = 250
    body = (
        "<defs>"
        '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'
        '<radialGradient id="sunfill" cx=".4" cy=".35" r=".75">'
        '<stop offset="0" stop-color="#fbd86e"/><stop offset="1" stop-color="%s"/></radialGradient>'
        '<clipPath id="inside"><rect x="6" y="6" width="%d" height="%d" rx="8"/></clipPath>'
        "</defs>" % (PAPER, SKY, SUN, W - 12, H - 12)
    )
    body += '<rect x="2" y="2" width="%d" height="%d" rx="10" fill="url(#sky)"/>' % (W - 4, H - 4)
    body += '<g clip-path="url(#inside)">'
    body += sun(668, 118, 62)
    for x, y, r in ((520, 40, 7), (790, 52, 6), (560, 196, 5), (470, 112, 4), (805, 190, 5)):
        body += sparkle(x, y, r, SUN_DEEP)
    # rolling hill on the right with the cottage, echoing the studio logo
    body += '<path d="M560 %dQ690 205 840 222L840 %dz" fill="#e9cf8f"/>' % (ground, H)
    body += tree(612, 236, 34) + tree(638, 232, 44)
    body += cottage(676, 226, 1.0)
    # ground strip
    body += '<rect x="0" y="%d" width="%d" height="%d" fill="#e9cf8f"/>' % (ground, W, H - ground)
    body += '<rect x="0" y="%d" width="%d" height="4" fill="%s"/>' % (ground, W, FOREST)
    for gx in range(8, W, 22):
        body += '<rect x="%d" y="%d" width="4" height="4" fill="%s"/>' % (gx, ground - 4, FOREST)
    # the cat walks across and hops into its box
    body += '<g class="walker">%s</g>' % cat(-40, ground - 27, 3)
    body += sprite(BOX, 540, ground - 32, 4, BOX_PALETTE)
    body += "</g>"
    # title
    body += text_path("PLAYER 1 HAS ENTERED THE GAME", 40, 40, 2, fill=SUN_DEEP)
    body += text_path("ABDUL MUHYI", 40, 66, 7, fill=INK, shadow=SUN)
    body += (
        '<text x="40" y="150" font-family="%s" font-size="18" font-style="italic" fill="%s">'
        "Robotics engineer · game &amp; app developer</text>"
        '<text x="40" y="176" font-family="%s" font-size="18" font-style="italic" fill="%s">'
        "Founder of Solaine Studio · Malaysia</text>" % (SERIF, INK_SOFT, SERIF, INK_SOFT)
    )
    body += '<g class="blink">%s%s</g>' % (
        text_path(">", 40, 204, 3, fill=RED),
        text_path("PRESS START", 58, 204, 3, fill=INK),
    )
    body += '<rect x="2" y="2" width="%d" height="%d" rx="10" fill="none" stroke="%s" stroke-width="4"/>' % (
        W - 4, H - 4, INK)
    style = (
        ".rays{transform-origin:668px 118px;animation:spin 40s linear infinite}"
        "@keyframes spin{to{transform:rotate(360deg)}}"
        ".tw{animation:tw 2.4s ease-in-out infinite}.tw:nth-of-type(2n){animation-delay:1.2s}"
        "@keyframes tw{50%{opacity:.25}}"
        ".blink{animation:blink 1.2s steps(1,end) infinite}@keyframes blink{50%{opacity:0}}"
        ".glow{animation:glow 3s ease-in-out infinite}@keyframes glow{50%{fill:#fbe39a}}"
        ".smoke{animation:smoke 4s ease-in-out infinite}@keyframes smoke{50%{opacity:.35;transform:translateY(-3px)}}"
        ".walker{animation:walk 16s linear infinite}"
        "@keyframes walk{0%{transform:translateX(0);opacity:1}82%{transform:translateX(586px);opacity:1}"
        "86%{transform:translateX(596px);opacity:0}100%{transform:translateX(596px);opacity:0}}"
        + WALK_CSS
    )
    save("banner.svg", svg(W, H, body, "Abdul Muhyi: robotics engineer, game and app developer, founder of Solaine Studio", style))


# ---------------------------------------------------------------- section plates

def diamond(x, y, s, fill):
    return '<path d="M%g %gL%g %gL%g %gL%g %gz" fill="%s"/>' % (x, y - s, x + s, y, x, y + s, x - s, y, fill)


def header(name, label, sub):
    W, H = 840, 64
    tw = measure(label, 4)
    pw = tw + 70
    x0 = (W - pw) / 2
    body = '<rect x="%g" y="8" width="%g" height="48" rx="8" fill="%s" stroke="%s" stroke-width="3"/>' % (
        x0, pw, NIGHT, SUN)
    body += diamond(x0 + 18, 32, 6, SUN) + diamond(x0 + pw - 18, 32, 6, SUN)
    body += text_path(label, W / 2, 18, 4, fill=SUN, shadow="#000000", anchor="middle")
    # dotted trail either side of the plate
    for side in (-1, 1):
        for i in range(6):
            cx = (x0 - 22 - i * 22) if side < 0 else (x0 + pw + 18 + i * 22)
            body += '<rect x="%g" y="29" width="6" height="6" fill="%s" opacity="%.2f"/>' % (
                cx, SUN_DEEP, 1 - i * 0.14)
    save(name, svg(W, H, body, sub))


# ---------------------------------------------------------------- quest cards

CARD_W, CARD_H = 410, 220


def card(name, title, tag, lines_text, chips, status, art, status_fill=FOREST, link_hint=""):
    body = window(0, 0, CARD_W, CARD_H)
    body += art
    tx = 164
    c, w = chip(tx, 22, tag, fill=SUN, color=INK, size=10)
    body += c
    size = min(21, 226 / (len(title) * 0.56))
    body += '<text x="%d" y="72" font-family="%s" font-size="%.1f" font-weight="700" fill="%s">%s</text>' % (
        tx, SERIF, size, INK, esc(title))
    for i, line in enumerate(wrap(lines_text, 31)[:5]):
        body += '<text x="%d" y="%d" font-family="%s" font-size="13" fill="%s">%s</text>' % (
            tx, 96 + i * 18, SERIF, INK_SOFT, esc(line))
    cx = tx
    for text in chips:
        c, w = chip(cx, 182, text, fill=PAPER_DEEP, color=INK, size=9)
        body += c
        cx += w + 6
    c, w = chip(CARD_W - 22 - (len(status) * 9 * 0.62 + 16), 182, status, fill=status_fill, color=PAPER, size=9)
    body += c
    style = (
        ".tw{animation:tw 2.6s ease-in-out infinite}.tw:nth-of-type(3n){animation-delay:1s}"
        ".tw:nth-of-type(3n+1){animation-delay:1.8s}@keyframes tw{50%{opacity:.2}}"
        ".flame{transform-box:fill-box;transform-origin:50% 100%;animation:flick 1.6s ease-in-out infinite}"
        "@keyframes flick{25%{transform:scale(.92,1.06) skewX(-3deg)}60%{transform:scale(1.05,.95) skewX(2deg)}}"
        ".halo{animation:halo 1.6s ease-in-out infinite}@keyframes halo{50%{opacity:.45}}"
        ".scan{animation:scan 2.2s ease-in-out infinite alternate}@keyframes scan{to{transform:translateY(46px)}}"
        ".bob{animation:bob 1.4s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-3px)}}"
        ".arm{transform-origin:52px 170px;animation:reach 4s ease-in-out infinite alternate}"
        "@keyframes reach{to{transform:rotate(6deg)}}"
        + WALK_CSS
    )
    save(name, svg(CARD_W, CARD_H, body, "%s: %s" % (title, lines_text), style))


def panel(fill, extra_defs=""):
    return extra_defs + (
        '<clipPath id="pc"><rect x="20" y="20" width="128" height="180" rx="6"/></clipPath>'
        '<rect x="20" y="20" width="128" height="180" rx="6" fill="%s" stroke="%s" stroke-width="2"/>' % (fill, INK)
    )


def art_pawstep():
    """The game's own title art, cropped to the calico cat, the stool and the box."""
    try:
        from PIL import Image
        im = Image.open(PAWSTEP_SRC).convert("RGB")
        im = im.crop((930, 0, 1561, im.height)).resize((256, 360), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=82, optimize=True)
        uri = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    except Exception as exc:  # fall back to the drawn scene
        print("pawstep art skipped:", exc)
        return art_pawstep_drawn()
    return panel(SKY) + (
        '<image href="%s" xlink:href="%s" x="20" y="20" width="128" height="180" clip-path="url(#pc)" '
        'preserveAspectRatio="xMidYMid slice"/>'
        '<rect x="20" y="20" width="128" height="180" rx="6" fill="none" stroke="%s" stroke-width="2"/>' % (uri, uri, INK))


def art_pawstep_drawn():
    out = panel(SKY)
    out += '<g clip-path="url(#pc)">'
    out += '<rect x="20" y="168" width="128" height="32" fill="#e9cf8f"/><rect x="20" y="168" width="128" height="3" fill="%s"/>' % FOREST
    for i, (px, py) in enumerate(((36, 186), (50, 180), (64, 188), (78, 182))):
        out += '<g opacity="%.2f">%s</g>' % (0.25 + i * 0.15, sprite(
            [".a.a.", "aaaaa", ".aaa."], px, py, 2, {"a": "#c98d4e"}))
    out += sprite(BOX, 88, 136, 4.5, BOX_PALETTE)
    out += '<g class="bob">%s</g>' % cat(36, 120, 3, walking=False)
    out += '<path d="M72 64h48a8 8 0 0 1 8 8v20a8 8 0 0 1-8 8h-28l-10 10v-10h-10a8 8 0 0 1-8-8v-20a8 8 0 0 1 8-8z" fill="%s" stroke="%s" stroke-width="2"/>' % (PAPER, INK)
    out += text_path("?", 96, 75, 2.5, fill=RED, anchor="middle")
    out += "</g>"
    return out


def art_pelita():
    out = panel(NIGHT)
    out += '<g clip-path="url(#pc)">'
    for x, y, r in ((40, 44, 4), (126, 60, 5), (60, 92, 3), (132, 120, 3), (34, 140, 3)):
        out += sparkle(x, y, r, SUN)
    out += '<circle class="halo" cx="84" cy="112" r="34" fill="%s" opacity=".25"/>' % SUN
    # brass oil lamp
    out += '<path d="M56 160Q84 186 112 160L104 148Q84 156 64 148z" fill="%s" stroke="%s" stroke-width="2"/>' % (SUN_DEEP, BROWN)
    out += '<ellipse cx="84" cy="148" rx="20" ry="6" fill="%s" stroke="%s" stroke-width="2"/>' % (SUN, BROWN)
    out += '<rect x="81" y="132" width="6" height="14" fill="%s"/>' % BROWN
    out += '<path class="flame" d="M84 92C96 108 96 122 84 132C72 122 72 108 84 92z" fill="#f6a43a"/>'
    out += '<path class="flame" d="M84 108C90 116 90 124 84 130C78 124 78 116 84 108z" fill="#fff1b8"/>'
    out += '<rect x="44" y="176" width="80" height="6" rx="3" fill="%s" opacity=".5"/>' % BROWN
    # two little gold rings for the wedding
    out += '<circle cx="46" cy="184" r="7" fill="none" stroke="%s" stroke-width="3"/>' % SUN
    out += '<circle cx="56" cy="184" r="7" fill="none" stroke="%s" stroke-width="3"/>' % SUN_DEEP
    out += "</g>"
    return out


def art_celestial():
    """The game's own art, cropped to the traveller and the walled city."""
    try:
        from PIL import Image
        im = Image.open(CELESTIAL_SRC).convert("RGB")
        w = round(im.height * 128 / 180)
        x0 = round(im.width * 0.70) - w // 2
        im = im.crop((x0, 0, x0 + w, im.height)).resize((256, 360), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=82, optimize=True)
        uri = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    except Exception as exc:
        print("celestial art skipped:", exc)
        return art_celestial_drawn()
    return panel(SKY) + (
        '<image href="%s" xlink:href="%s" x="20" y="20" width="128" height="180" clip-path="url(#pc)" '
        'preserveAspectRatio="xMidYMid slice"/>'
        '<rect x="20" y="20" width="128" height="180" rx="6" fill="none" stroke="%s" stroke-width="2"/>' % (uri, uri, INK))


def art_celestial_drawn():
    defs = (
        '<linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="%s"/><stop offset=".7" stop-color="%s"/><stop offset="1" stop-color="#7a6aa0"/></linearGradient>'
        % (NIGHT, INK)
    )
    out = "<defs>%s</defs>" % defs
    out += panel("url(#dusk)")
    out += '<g clip-path="url(#pc)">'
    for x, y, r in ((36, 40, 3), (70, 30, 4), (110, 46, 3), (134, 76, 4), (50, 78, 3), (96, 70, 2.5)):
        out += sparkle(x, y, r, "#fff4cf")
    out += '<circle cx="118" cy="44" r="13" fill="#fff4cf"/><circle cx="124" cy="40" r="12" fill="%s"/>' % NIGHT
    # broken arches
    stone = "#c9bfd8"
    out += '<path d="M34 170V116A26 26 0 0 1 86 116V170H76V118A16 16 0 0 0 44 118V170z" fill="%s"/>' % stone
    out += '<path d="M96 170V124A20 20 0 0 1 120 110L124 118A12 12 0 0 0 106 128V170z" fill="%s"/>' % stone
    out += '<rect x="122" y="152" width="14" height="18" fill="%s"/>' % stone
    out += '<rect x="20" y="168" width="128" height="32" fill="#5f7d5a"/>'
    for gx in range(22, 148, 9):
        out += '<rect x="%d" y="164" width="3" height="5" fill="#5f7d5a"/>' % gx
    # Sorrel and the patrol dog
    out += sprite(["o..o", "oooo", "eooe", "oooo"], 52, 152, 3, {"o": GINGER, "e": INK})
    out += sprite(["b...", "bbbb", "bbbb", "b..b"], 46, 158, 3, {"b": GINGER})
    out += sprite(["d...d", "ddddd", "edede", "ddddd"], 88, 148, 3, {"d": "#a8743f", "e": INK})
    out += sprite(["ddddd.", "ddddd.", "d...d."], 84, 160, 3.4, {"d": "#a8743f"})
    out += "</g>"
    return out


def art_research():
    out = panel(PAPER_DEEP)
    out += '<g clip-path="url(#pc)">'
    for gx in range(28, 148, 12):
        out += '<path d="M%d 20V200" stroke="%s" stroke-width=".6" opacity=".35"/>' % (gx, INK_SOFT)
    for gy in range(28, 200, 12):
        out += '<path d="M20 %dH148" stroke="%s" stroke-width=".6" opacity=".35"/>' % (gy, INK_SOFT)
    # docking target with a detection box
    out += '<rect x="102" y="150" width="30" height="18" rx="3" fill="%s"/>' % RED
    out += '<rect x="110" y="146" width="14" height="6" fill="%s"/>' % BROWN
    out += '<rect x="96" y="126" width="42" height="48" fill="none" stroke="%s" stroke-width="2" stroke-dasharray="5 3"/>' % FOREST
    out += '<rect x="96" y="114" width="34" height="12" fill="%s"/>' % FOREST
    out += '<text x="99" y="123" font-family="%s" font-size="8" font-weight="700" fill="%s">dock</text>' % (MONO, PAPER)
    out += '<rect class="scan" x="98" y="128" width="38" height="2" fill="%s" opacity=".7"/>' % FOREST
    # UR5e-style arm
    out += '<rect x="34" y="172" width="36" height="12" rx="3" fill="%s"/>' % INK
    out += '<g class="arm">'
    out += '<path d="M52 170L52 116L96 86" fill="none" stroke="#9aa3c8" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>'
    out += '<path d="M96 86L112 104" fill="none" stroke="#9aa3c8" stroke-width="9" stroke-linecap="round"/>'
    for jx, jy, jr in ((52, 170, 9), (52, 116, 8), (96, 86, 7), (112, 104, 6)):
        out += '<circle cx="%d" cy="%d" r="%d" fill="%s"/><circle cx="%d" cy="%d" r="%g" fill="#cfd5ec"/>' % (
            jx, jy, jr, INK, jx, jy, jr / 2.4)
    out += '<rect x="106" y="106" width="14" height="10" rx="2" fill="%s"/><circle cx="116" cy="111" r="3" fill="%s"/>' % (INK, SUN)
    out += '<path d="M116 114L98 128M116 114L136 128" stroke="%s" stroke-width="1" stroke-dasharray="2 2"/>' % SUN_DEEP
    out += "</g></g>"
    return out


def guild_card():
    W, H = 840, 240
    logo = ""
    try:
        from PIL import Image
        im = Image.open(LOGO_SRC).convert("RGB").resize((360, 360), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=84, optimize=True)
        logo = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    except Exception as exc:  # the card still renders without the logo
        print("logo skipped:", exc)
    body = window(0, 0, W, H)
    body += '<clipPath id="lc"><circle cx="128" cy="120" r="92"/></clipPath>'
    body += '<circle cx="128" cy="120" r="96" fill="%s"/>' % SUN
    if logo:
        body += '<image href="%s" xlink:href="%s" x="36" y="28" width="184" height="184" clip-path="url(#lc)"/>' % (logo, logo)
    body += '<circle cx="128" cy="120" r="94" fill="none" stroke="%s" stroke-width="4"/>' % INK
    tx = 262
    c, w = chip(tx, 30, "GUILD HALL · HOME BASE", fill=SUN, color=INK, size=10)
    body += c
    body += text_path("SOLAINE STUDIO", tx, 64, 5, fill=INK, shadow=SUN)
    for i, line in enumerate((
        "An independent game and app studio based in Malaysia.",
        "Every quest on this page is built under its roof:",
        "cozy games, useful apps, and stories with heart.",
    )):
        body += '<text x="%d" y="%d" font-family="%s" font-size="16" fill="%s">%s</text>' % (
            tx, 124 + i * 23, SERIF, INK_SOFT, esc(line))
    bx, by = tx, 182
    bw = measure("ENTER SOLAINESTUDIO.COM", 2) + 46
    body += '<g class="pulse"><rect x="%d" y="%d" width="%d" height="36" rx="6" fill="%s"/>' % (bx, by, bw, INK)
    body += text_path(">", bx + 14, by + 11, 2, fill=SUN)
    body += text_path("ENTER SOLAINESTUDIO.COM", bx + 30, by + 11, 2, fill=PAPER) + "</g>"
    style = ".pulse{animation:pulse 2s ease-in-out infinite}@keyframes pulse{50%{opacity:.78}}"
    save("solaine-studio.svg", svg(W, H, body, "Solaine Studio: an independent game and app studio based in Malaysia", style))


# ---------------------------------------------------------------- buttons and footer

ICONS = {
    "web": ["..###..", ".#.#.#.", "#..#..#", "#######", "#..#..#", ".#.#.#.", "..###.."],
    "in": ["#######", "#.##..#", "#######", "#.#.#.#", "#.#.#.#", "#.#.#.#", "#######"],
    "mail": ["#######", "##...##", "#.#.#.#", "#..#..#", "#.....#", "#.....#", "#######"],
    "doc": ["#####..", "#...##.", "#.....#", "#.###.#", "#.....#", "#.###.#", "#######"],
    "note": ["...####", "...#..#", "...#..#", "...#..#", ".###.##", "####.##", ".##...."],
}


def button(name, icon, label):
    W, H = 200, 52
    body = '<rect x="2" y="6" width="%d" height="%d" rx="8" fill="%s"/>' % (W - 4, H - 8, "#000000")
    body += '<rect x="2" y="2" width="%d" height="%d" rx="8" fill="%s" stroke="%s" stroke-width="3"/>' % (
        W - 4, H - 8, NIGHT, SUN)
    body += sprite(ICONS[icon], 18, 12, 3, {"#": SUN})
    body += text_path(label, 52, 15, 2.5, fill=PAPER)
    save(name, svg(W, H, body, label.title()))


def footer():
    W, H = 840, 96
    body = text_path("THANKS FOR PLAYING!", W / 2, 14, 4, fill=SUN_DEEP, shadow=INK, anchor="middle")
    body += '<g class="blink">%s</g>' % text_path("CONTINUE?  YES  *", W / 2, 58, 2.5, fill=RED, anchor="middle")
    body += '<g class="walker">%s</g>' % cat(-50, 66, 2)
    style = (
        ".blink{animation:blink 1.4s steps(1,end) infinite}@keyframes blink{50%{opacity:0}}"
        ".walker{animation:walk 14s linear infinite}@keyframes walk{to{transform:translateX(900px)}}" + WALK_CSS
    )
    save("footer.svg", svg(W, H, body, "Thanks for playing!", style))


def main():
    banner()
    header("h-quests.svg", "QUEST LOG", "Quest log: current projects")
    header("h-stats.svg", "PLAYER STATS", "Player stats from GitHub")
    header("h-music.svg", "NOW SPINNING", "Now spinning on Spotify")
    header("h-inventory.svg", "INVENTORY", "Inventory: tools and languages")
    header("h-save.svg", "SAVE POINT", "Save point: find me online")
    guild_card()
    card("quest-pawstep.svg", "Just One More Pawstep", "QUEST 01 · GAME",
         "A puzzle game about guiding a cat into a box. One more step... just one more.",
         ["PUZZLE", "CATS"], "IN PROGRESS", art_pawstep())
    card("quest-pelita.svg", "Pelita Wedding Planner", "QUEST 02 · APP",
         "A wedding planner app designed around Malaysian weddings.",
         ["APP", "MALAYSIA"], "IN PROGRESS", art_pelita())
    card("quest-celestial.svg", "Celestial Gate", "QUEST 03 · UNREAL ENGINE",
         "Sorrel the ginger cat wakes beneath broken arches. A young patrol dog offers him a paw, "
         "and beyond nine ancient trials there may be a way home.",
         ["UNREAL", "STORY"], "IN PROGRESS", art_celestial())
    card("quest-research.svg", "Robot Arm Docking", "CLEARED · RESEARCH",
         "A camera and YOLOv8 helped a UR5e robot arm locate a docking target and move toward it.",
         ["YOLOV8", "UR5E"], "CLEARED", art_research(), status_fill=SUN_DEEP)
    button("btn-website.svg", "web", "WEBSITE")
    button("btn-linkedin.svg", "in", "LINKEDIN")
    button("btn-email.svg", "mail", "EMAIL")
    button("btn-resume.svg", "doc", "RESUME")
    button("btn-spotify.svg", "note", "SPOTIFY")
    footer()


if __name__ == "__main__":
    main()
