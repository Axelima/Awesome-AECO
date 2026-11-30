"""Regenerate the Maker Blueprint brand assets in brand/.

Writes logo-light.svg, logo-dark.svg, og-card.svg and linkedin-banner.svg with
every piece of text converted to outlines (Archivo + JetBrains Mono), so the
SVGs render identically on GitHub, in social previews and without fonts.
brand/icon.svg (the square mark) is hand-edited and is NOT generated.

Usage (from the repo root):
    python3 -m venv /tmp/brand-venv && /tmp/brand-venv/bin/pip install fonttools
    /tmp/brand-venv/bin/python scripts/generate_brand.py          # SVGs only
    /tmp/brand-venv/bin/python scripts/generate_brand.py --png    # + PNGs (needs rsvg-convert)

Fonts (SIL OFL) are downloaded once from github.com/google/fonts into
scripts/.font-cache/ (gitignored).
"""
import sys, os, subprocess, urllib.request
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "brand")
FONT_DIR = os.path.join(HERE, ".font-cache")
FONT_URLS = {
    "Archivo.ttf": "https://github.com/google/fonts/raw/main/ofl/archivo/Archivo%5Bwdth,wght%5D.ttf",
    "JetBrainsMono.ttf": "https://github.com/google/fonts/raw/main/ofl/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf",
}

def ensure_fonts():
    os.makedirs(FONT_DIR, exist_ok=True)
    for name, url in FONT_URLS.items():
        path = os.path.join(FONT_DIR, name)
        if not os.path.exists(path):
            print("downloading", name)
            urllib.request.urlretrieve(url, path)

ensure_fonts()

BLUE, BLUE_DEEP, CYAN = "#1e88e5", "#1565c0", "#4fc3f7"
RED, YELLOW, INK, WHITE = "#e53935", "#ffd600", "#111111", "#ffffff"
PAPER, GRID = "#fcfcfa", "#cfe3f6"
NAVY, NAVY_GRID, ON_DARK = "#0c1729", "#1d3557", "#f5f7fa"

_fonts = {}
def font(name, **axes):
    key = (name, tuple(sorted(axes.items())))
    if key not in _fonts:
        f = TTFont(os.path.join(FONT_DIR, name))
        _fonts[key] = instancer.instantiateVariableFont(f, axes)
    return _fonts[key]

DISPLAY = lambda: font("Archivo.ttf", wght=900, wdth=112)
DISPLAY_SEMI = lambda: font("Archivo.ttf", wght=600, wdth=100)
MONO = lambda: font("JetBrainsMono.ttf", wght=700)

def text_path(f, text, size, x, y, tracking=0.0, anchor="start"):
    """Return (svg path d, advance width) for text with baseline at y."""
    cmap = f.getBestCmap(); gs = f.getGlyphSet(); upm = f["head"].unitsPerEm
    s = size / upm
    names = [cmap[ord(c)] for c in text]
    hmtx = f["hmtx"]
    width = sum(hmtx[n][0] * s for n in names) + tracking * size * (len(names) - 1)
    if anchor == "middle": x -= width / 2
    elif anchor == "end": x -= width
    pen = SVGPathPen(gs, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))
    cx = x
    for n in names:
        tp = TransformPen(pen, (s, 0, 0, -s, cx, y))
        gs[n].draw(tp)
        cx += hmtx[n][0] * s + tracking * size
    return pen.getCommands(), width

def tpath(f, text, size, x, y, fill, tracking=0.0, anchor="start", extra=""):
    d, w = text_path(f, text, size, x, y, tracking, anchor)
    return f'<path d="{d}" fill="{fill}"{extra}/>', w

def wordmark(x, y, scale, ink, shadow=YELLOW, strap=True, strap_text="OPEN-SOURCE TOOLKIT"):
    """Stacked AWESOME / AECO wordmark with yellow offset shadow. (x,y)=top-left. Returns svg, width, height."""
    s = scale
    parts = []
    l1, w1 = text_path(DISPLAY(), "AWESOME", 66 * s, x, y + 58 * s, 0.01)
    l2, w2 = text_path(DISPLAY(), "AECO", 118 * s, x - 3 * s, y + 160 * s, 0.0)
    off1, off2 = 5 * s, 7 * s
    for d, off in ((l1, off1), (l2, off2)):
        parts.append(f'<path d="{d}" transform="translate({off:.2f} {off:.2f})" fill="{shadow}" stroke="{shadow}" stroke-width="{5*s:.2f}" stroke-linejoin="round"/>')
        parts.append(f'<path d="{d}" fill="{ink}"/>')
    h = 160 * s
    w = max(w1, w2)
    if strap:
        sp, sw = tpath(MONO(), strap_text, 26.5 * s, x + 2 * s, y + 204 * s, ink, 0.04)
        parts.append(sp)
        h = 204 * s
        w = max(w, sw)
    return "\n  ".join(parts), w, h

def compass_sheet(tx, ty, k, grid_lines=True):
    """Blueprint sheet + compass 'A' (from the horizontal logo). Native box 0..262 x 0..290."""
    g = f'''<g transform="translate({tx:.2f} {ty:.2f}) scale({k:.4f})">
    <rect x="36" y="64" width="190" height="190" fill="{BLUE}" stroke="{INK}" stroke-width="7"/>
    <g stroke="{CYAN}" stroke-width="3" fill="none">
      <rect x="50" y="78" width="162" height="162"/>
      <path d="M77 78V240M104 78V240M131 78V240M158 78V240M185 78V240M50 105H212M50 132H212M50 159H212M50 186H212M50 213H212"/>
    </g>
    <g fill="{RED}" stroke="{INK}" stroke-width="6" stroke-linejoin="round">
      <rect x="121" y="18" width="20" height="50" rx="3"/>
      <path d="M131 68C150 68 160 82 160 98C160 108 156 114 152 118L212 262L194 268L131 122L68 268L50 262L110 118C106 114 102 108 102 98C102 82 112 68 131 68Z"/>
      <rect x="44" y="172" width="174" height="20" rx="10"/>
    </g>
    <circle cx="131" cy="96" r="11" fill="{BLUE}" stroke="{INK}" stroke-width="6"/>
    <g stroke="{INK}" stroke-width="6" stroke-linecap="round"><path d="M59 266L52 288M203 266L210 288"/></g>
  </g>'''
    return g

def grid(w, h, step, color, width=1.5):
    vs = "".join(f"M{x} 0V{h}" for x in range(step, w, step))
    hs = "".join(f"M0 {y}H{w}" for y in range(step, h, step))
    return f'<path d="{vs}{hs}" stroke="{color}" stroke-width="{width}" fill="none"/>'

def svg(w, h, label, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">
  <title>{label}</title>
  {body}
</svg>
'''

def write(name, content):
    p = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(content)
    print("wrote", p)

# ---------- Horizontal logo (light / dark) ----------
def logo(dark):
    ink = ON_DARK if dark else INK
    wm, ww, wh = wordmark(268, 64, 1.0, ink)
    body = compass_sheet(0, 0, 1.0) + "\n  " + wm
    W = int(268 + ww + 16)
    return svg(W, 300, "Awesome AECO — Open-Source Toolkit", body)

write("logo-light.svg", logo(False))
write("logo-dark.svg", logo(True))


# ---------- OpenGraph card 1200x630 ----------
def og():
    W, H = 1200, 630
    parts = [f'<rect width="{W}" height="{H}" fill="{PAPER}"/>', grid(W, H, 30, GRID)]
    parts.append(f'<rect x="10" y="10" width="{W-20}" height="{H-20}" fill="none" stroke="{INK}" stroke-width="8"/>')
    parts.append(compass_sheet(70, 92, 1.2))
    wm, ww, wh = wordmark(430, 118, 1.25, INK, strap=False)
    parts.append(wm)
    # eyebrow
    eb, ebw = text_path(MONO(), "OPEN-SOURCE AECO DIRECTORY", 20, 0, 0, 0.04)
    parts.append(f'<rect x="430" y="66" width="{ebw+28:.1f}" height="36" fill="{YELLOW}" stroke="{INK}" stroke-width="3"/>')
    parts.append(tpath(MONO(), "OPEN-SOURCE AECO DIRECTORY", 20, 444, 91, INK, 0.04)[0])
    t1, _ = tpath(DISPLAY_SEMI(), "Curated open-source tools, libraries & standards for", 27, 432, 384, INK)
    t2, _ = tpath(DISPLAY_SEMI(), "Architecture, Engineering, Construction & Operations.", 27, 432, 420, INK)
    parts += [t1, t2]
    # category chips
    chips = ["BIM & IFC", "CAD & PARAMETRIC", "SIMULATION", "DIGITAL TWINS", "AI & MCP", "GIS"]
    cx, cy = 70, 486
    for c in chips:
        d, w = text_path(MONO(), c, 17, 0, 0, 0.02)
        bw = w + 26
        if cx + bw > W - 70:
            cx, cy = 70, cy + 50
        parts.append(f'<rect x="{cx}" y="{cy}" width="{bw:.1f}" height="36" rx="4" fill="{WHITE}" stroke="{INK}" stroke-width="3"/>')
        parts.append(tpath(MONO(), c, 17, cx + 13, cy + 24, INK, 0.02)[0])
        cx += bw + 12
    parts.append(tpath(MONO(), "awesome-aeco.org", 22, W - 70, 580, BLUE_DEEP, 0.02, anchor="end")[0])
    return svg(W, H, "Awesome AECO — Curated open-source resources for AECO", "\n  ".join(parts))

write("og-card.svg", og())

# ---------- LinkedIn banner 2256x382 ----------
def banner():
    W, H = 2256, 382
    parts = [f'<rect width="{W}" height="{H}" fill="{PAPER}"/>', grid(W, H, 32, GRID)]
    # profile photo overlaps the bottom-left on LinkedIn: keep content right of ~600px
    parts.append(compass_sheet(560, 40, 1.03))
    wm, ww, wh = wordmark(850, 74, 1.13, INK, strap=False)
    parts.append(wm)
    t1, tw = tpath(DISPLAY_SEMI(), "Curated open-source tools for Architecture,", 31, 1420, 150, INK)
    t2, _ = tpath(DISPLAY_SEMI(), "Engineering, Construction & Operations.", 31, 1420, 194, INK)
    parts += [t1, t2]
    parts.append(f'<rect x="1420" y="232" width="300" height="48" fill="{YELLOW}" stroke="{INK}" stroke-width="3"/>')
    parts.append(tpath(MONO(), "awesome-aeco.org", 24, 1420 + 150, 264, INK, 0.02, anchor="middle")[0])
    return svg(W, H, "Awesome AECO — Open-source hub for Architecture, Engineering, Construction and Operations", "\n  ".join(parts))

write("linkedin-banner.svg", banner())

# ---------- PNG renders ----------
if "--png" in sys.argv:
    for svg_name, png_name, width in (
        ("icon.svg", "icon.png", 512),
        ("icon.svg", "icon-512.png", 512),
        ("og-card.svg", "og-card.png", 1200),
        ("linkedin-banner.svg", "linkedin-banner.png", 2256),
    ):
        subprocess.run(["rsvg-convert", "-w", str(width), os.path.join(OUT, svg_name),
                        "-o", os.path.join(OUT, png_name)], check=True)
        print("wrote", os.path.join(OUT, png_name))

    # ---------- Browser, home-screen and app icons (all from icon.svg) ----------
    import re, struct, tempfile

    def render(svg_path, width, out_path):
        subprocess.run(["rsvg-convert", "-w", str(width), svg_path, "-o", out_path], check=True)

    icon_svg = os.path.join(OUT, "icon.svg")
    render(icon_svg, 192, os.path.join(OUT, "icon-192.png"))          # web manifest
    render(icon_svg, 180, os.path.join(OUT, "apple-touch-icon.png"))  # iOS home screen
    print("wrote icon-192.png, apple-touch-icon.png")

    # Maskable icon: Android crops to a circle or squircle, so the whole tile (288px) fits inside the
    # central 80% safe zone on a Paper White square.
    inner = open(icon_svg).read()
    inner = re.sub(r"<\?xml[^>]*>", "", inner)
    inner = re.sub(r"^\s*<svg\b[^>]*>|</svg>\s*$", "", inner.strip())  # keep only the drawing
    maskable = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">'
                f'<rect width="512" height="512" fill="{PAPER}"/>'
                f'<g transform="translate(112 112) scale(0.5625)">{inner}</g></svg>')
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False) as fh:
        fh.write(maskable)
    render(fh.name, 512, os.path.join(OUT, "icon-maskable-512.png"))
    os.unlink(fh.name)
    print("wrote icon-maskable-512.png")

    # favicon.ico with 16, 32 and 48 px PNG frames (PNG-in-ICO, no extra dependencies).
    frames = []
    with tempfile.TemporaryDirectory() as tmp:
        for size in (16, 32, 48):
            out = os.path.join(tmp, f"{size}.png")
            render(icon_svg, size, out)
            frames.append((size, open(out, "rb").read()))
    header = struct.pack("<HHH", 0, 1, len(frames))
    offset = 6 + 16 * len(frames)
    entries, blobs = b"", b""
    for size, data in frames:
        entries += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(data), offset + len(blobs))
        blobs += data
    with open(os.path.join(OUT, "favicon.ico"), "wb") as fh:
        fh.write(header + entries + blobs)
    print("wrote favicon.ico")
