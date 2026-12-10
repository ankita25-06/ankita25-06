"""Builds bento.svg: a rounded "bento box" banner for the profile README.
It embeds the freshly generated 3D contribution graph, so run it after the 3D step.
Edit the TEXT section below to change any wording."""
import html, pathlib, re, textwrap

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "profile-3d-contrib" / "profile-moon.svg"
OUT = ROOT / "bento.svg"

# ------------------------------------------------------------------ TEXT
ROLE_PILL = "AI  ·  ML  ·  FULL-STACK"
BAR_TEXT = "Hey everyone, I'm Ankita"
ABOUT = ("I’m a Computer Science student and web development intern passionate about "
         "building interactive web applications, exploring AI agents, and solving "
         "algorithmic challenges. I enjoy merging tech with creativity, turning abstract "
         "concepts into functional tools, crisp user interfaces, and visual art.")
SIGNATURE = "— ANKITA MALLIK"
STACK = ["Python", "JavaScript", "React", "Next.js", "Node.js", "HTML5", "CSS3",
         "WordPress", "Git", "Vercel"]
WORK = [
    ("Current Focus", "AI, ML & Full-Stack Web Development"),
    ("Interests", "Agentic AI & Interactive 3D Web Development"),
    ("Collaborative Work", "the-blueprint-advisory, UIG-website, Vaat-no-Vepar, Crazy-virality"),
    ("Featured Projects", "Felinehub, PTCG-game, Flight-agent, Zenith"),
]

# ------------------------------------------------------------------ COLOURS
CREAM, GREEN = "#F0EDE4", "#004741"
MAROON, BRIGHT, WHITE, GREY = GREEN, "#A9CFC5", CREAM, "#C5D4CE"
FRAME, TILE, BORDER = "url(#bn-frame)", "url(#bn-tile)", "url(#bn-edge)"
FONT = "'Segoe UI','Helvetica Neue',Arial,sans-serif"

W, H = 1000, 720
esc = lambda t: html.escape(t, quote=False)


def wrap(text, width, fs, bold=False):
    cw = fs * (0.60 if bold else 0.55)
    return textwrap.wrap(text, max(8, int(width / cw)))


def text(x, y, s, fs=13, fill=WHITE, weight=400, anchor="start", ls=0):
    extra = f' letter-spacing="{ls}"' if ls else ""
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{fs}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{esc(s)}</text>')


def lshape(x0, y0, x1, y1, cx, cy, r=34, rc=26):
    """Big tile with a rectangular notch cut out of its bottom-right corner."""
    return (f"M{x0+r},{y0} H{x1-r} A{r},{r} 0 0 1 {x1},{y0+r} V{cy-r} "
            f"A{r},{r} 0 0 1 {x1-r},{cy} H{cx+rc} A{rc},{rc} 0 0 0 {cx},{cy+rc} "
            f"V{y1-r} A{r},{r} 0 0 1 {cx-r},{y1} H{x0+r} A{r},{r} 0 0 1 {x0},{y1-r} "
            f"V{y0+r} A{r},{r} 0 0 1 {x0+r},{y0} Z")


def load_graph():
    if not SRC.exists():
        return None
    s = SRC.read_text(encoding="utf-8")
    s = re.sub(r"<\?xml[^>]*\?>", "", s)
    s = re.sub(r"<!DOCTYPE[^>]*>", "", s)
    m = re.search(r"<svg\b([^>]*)>", s, re.S)
    if not m:
        return None
    attrs = m.group(1)
    vb = re.search(r'viewBox="([^"]+)"', attrs)
    if vb:
        x0, y0, vw, vh = [float(v) for v in vb.group(1).replace(",", " ").split()]
    else:
        w = re.search(r'\bwidth="([\d.]+)', attrs)
        h = re.search(r'\bheight="([\d.]+)', attrs)
        if not (w and h):
            return None
        x0 = y0 = 0.0
        vw, vh = float(w.group(1)), float(h.group(1))
    inner = s[m.end(): s.rindex("</svg>")]
    return x0, y0, vw, vh, inner


# ------------------------------------------------------------------ LAYOUT
X0, X1 = 96, 688            # big tile (left/right)
Y0, Y1 = 20, 700            # big tile (top/bottom)
CX, CY = 340, 430           # corner of the notch
RX0, RX1 = 700, 980         # right column
parts = []
add = parts.append

big_path = lshape(X0, Y0, X1, Y1, CX, CY)

add(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
    f'width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
    f'aria-label="Ankita Mallik: 3D contribution graph, about me, tech stack, work and focus">')
add(f'<defs><clipPath id="bn-big"><path d="{big_path}"/></clipPath>'
    '<linearGradient id="bn-frame" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F0EDE4"/>'
    '<stop offset="0.5" stop-color="#7d9b94"/><stop offset="1" stop-color="#004741"/></linearGradient>'
    '<linearGradient id="bn-tile" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a5c53"/>'
    '<stop offset="1" stop-color="#00302c"/></linearGradient>'
    '<linearGradient id="bn-edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F0EDE4" stop-opacity="0.85"/>'
    '<stop offset="1" stop-color="#F0EDE4" stop-opacity="0.15"/></linearGradient>'
    '<linearGradient id="bn-cream" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F0EDE4"/>'
    '<stop offset="1" stop-color="#BFD0CA"/></linearGradient></defs>')

# outer frame
add(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="40" fill="{FRAME}" stroke="#F0EDE4" stroke-opacity="0.35" stroke-width="2"/>')

# sidebar
add(f'<circle cx="50" cy="52" r="30" fill="{TILE}" stroke="{BORDER}" stroke-width="1.5"/>')
add(f'<g transform="translate(50 52)"><path d="M0,-13 C1.5,-5 5,-1.5 13,0 C5,1.5 1.5,5 0,13 '
    f'C-1.5,5 -5,1.5 -13,0 C-5,-1.5 -1.5,-5 0,-13Z" fill="{WHITE}"/></g>')
add(f'<rect x="22" y="96" width="56" height="604" rx="28" fill="{TILE}" stroke="{BORDER}" stroke-width="1.5"/>')
for i, yy in enumerate([132, 176, 220, 264, 308]):
    add(f'<rect x="44" y="{yy}" width="12" height="12" rx="4" fill="{CREAM if i == 0 else "#4f7d74"}"/>')
add(f'<rect x="44" y="600" width="12" height="12" rx="4" fill="#4f7d74"/>')
add(f'<circle cx="50" cy="662" r="22" fill="url(#bn-cream)" stroke="{BRIGHT}" stroke-width="1.5"/>')
add(f'<circle cx="90" cy="336" r="13" fill="{GREEN}" stroke="{BORDER}" stroke-width="1.5"/>')

# big tile + 3D graph
add(f'<path d="{big_path}" fill="#00302c" stroke="{BORDER}" stroke-width="1.5"/>')
g = load_graph()
gx, gy, gw, gh = X0 + 6, Y0 + 6, (X1 - X0) - 12, (CY - Y0) - 12
if g:
    vx, vy, vw, vh, inner = g
    sc = min(gw / vw, gh / vh)
    dw, dh = vw * sc, vh * sc
    add('<g clip-path="url(#bn-big)">')
    add(f'<svg x="{gx + (gw-dw)/2:.1f}" y="{gy + (gh-dh)/2:.1f}" width="{dw:.1f}" height="{dh:.1f}" '
        f'viewBox="{vx} {vy} {vw} {vh}" overflow="hidden">{inner}</svg>')
    add('</g>')
else:
    add(text(X0 + (X1 - X0) / 2, Y0 + (CY - Y0) / 2, "3D contribution graph loads after the first workflow run",
             14, GREY, anchor="middle"))

# light bar with sparkle (bottom-left of the big tile)
add(f'<rect x="{X0+22}" y="652" width="214" height="34" rx="17" fill="url(#bn-cream)"/>')
add(f'<circle cx="{X0+39}" cy="669" r="12" fill="{GREEN}"/>')
add(f'<g transform="translate({X0+39} 669) scale(0.5)"><path d="M0,-13 C1.5,-5 5,-1.5 13,0 C5,1.5 1.5,5 0,13 '
    f'C-1.5,5 -5,1.5 -13,0 C-5,-1.5 -1.5,-5 0,-13Z" fill="#fff"/></g>')
add(text(X0 + 60, 674, BAR_TEXT, 13, GREEN, 600))

# about tile (inside the notch)
AX, AY = CX + 12, CY + 12
AW, AH = X1 - AX, Y1 - AY
add(f'<rect x="{AX}" y="{AY}" width="{AW}" height="{AH}" rx="30" fill="{TILE}" stroke="{BORDER}" stroke-width="1.5"/>')
add(text(AX + 24, AY + 38, "ABOUT ME", 18, WHITE, 800, ls=1.5))
add(f'<rect x="{AX+24}" y="{AY+48}" width="44" height="3" rx="1.5" fill="{BRIGHT}"/>')
ty = AY + 76
for line in wrap(ABOUT, AW - 48, 13):
    add(text(AX + 24, ty, line, 13, GREY))
    ty += 18.5
add(text(AX + 24, min(ty + 8, AY + AH - 16), SIGNATURE, 13, BRIGHT, 700, ls=1))

# right column: role pill
add(f'<rect x="{RX0}" y="20" width="{RX1-RX0}" height="38" rx="19" fill="url(#bn-cream)"/>')
add(text((RX0 + RX1) / 2, 44, ROLE_PILL, 12.5, GREEN, 700, "middle", 1.5))

# tech stack tile
TY0, TY1 = 70, 322
add(f'<rect x="{RX0}" y="{TY0}" width="{RX1-RX0}" height="{TY1-TY0}" rx="30" fill="{TILE}" stroke="{BORDER}" stroke-width="1.5"/>')
add(text(RX0 + 24, TY0 + 38, "TECH STACK", 16, WHITE, 800, ls=1.2))
px, py = RX0 + 22, TY0 + 62
maxx = RX1 - 22
for i, name in enumerate(STACK):
    pw = len(name) * 7.4 + 24
    if px + pw > maxx:
        px, py = RX0 + 22, py + 40
    light = i % 2 == 0
    fill = "url(#bn-cream)" if light else "#00302c"
    stroke = "none" if light else CREAM
    add(f'<rect x="{px:.1f}" y="{py}" width="{pw:.1f}" height="30" rx="15" fill="{fill}" stroke="{stroke}" stroke-opacity="0.5" stroke-width="1"/>')
    add(text(round(px + pw / 2, 1), py + 20, name, 12.5, GREEN if light else CREAM, 600, "middle"))
    px += pw + 8
tech_bottom = py + 30

# work & focus tile
WY0 = TY1 + 12
add(f'<rect x="{RX0}" y="{WY0}" width="{RX1-RX0}" height="{Y1-WY0}" rx="30" fill="{TILE}" stroke="{BORDER}" stroke-width="1.5"/>')
add(text(RX0 + 24, WY0 + 38, "WORK & FOCUS", 16, WHITE, 800, ls=1.2))
wy = WY0 + 70
for label, value in WORK:
    add(f'<circle cx="{RX0+30}" cy="{wy-4}" r="3.5" fill="{BRIGHT}"/>')
    add(text(RX0 + 44, wy, label, 13, BRIGHT, 700))
    wy += 19
    for line in wrap(value, RX1 - RX0 - 68, 13):
        add(text(RX0 + 44, wy, line, 13, GREY))
        wy += 18.5
    wy += 14
work_bottom = wy

add("</svg>")
svg = "\n".join(parts)
OUT.write_text(svg, encoding="utf-8")
print(f"wrote {OUT.name}: {len(svg)} bytes; graph={'yes' if g else 'placeholder'}; "
      f"tech bottom={tech_bottom} (limit {TY1}); work bottom={work_bottom:.0f} (limit {Y1}); about text ends {ty:.0f} (limit {AY+AH})")
