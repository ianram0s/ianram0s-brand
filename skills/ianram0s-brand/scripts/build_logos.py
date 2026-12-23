"""Draw every logo, icon and social image of the ianram0s brand.

The mark is geometry, not live text: a "10" where a square dot turns the 1 into an i
and a 58 degree cut slashes the 0. Edit the numbers here, run the script, and every
file in assets/ follows.

  pip install -r requirements.txt
  python3 build_logos.py            all SVGs, PNGs, icons and social images
  python3 build_logos.py --svg      SVGs only (no Chrome needed)
"""
import io, math, pathlib, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

import pathops
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

import render

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

VOID, FROST, EMBER, EMBER_LIGHT_BG = "#0B0C0E", "#F3F4F4", "#FF5C2E", "#EB430F"
ANGLE = 58  # the cut; the arm of the 1 is parallel to it
TAN = math.tan(math.radians(ANGLE))
STROKE, ZERO_W, ZERO_H = 32, 112, 150

COLORS = {
    "on-dark": dict(ink=FROST, accent=EMBER),
    "on-light": dict(ink=VOID, accent=EMBER_LIGHT_BG),
    "white": dict(ink="#FFFFFF", accent="#FFFFFF"),
    "black": dict(ink="#000000", accent="#000000"),
}

# ---------------------------------------------------------------- geometry
# A shape is a list of (path, role); role is "ink" or "accent". The y axis points down.


def path(d, t=(1, 0, 0, 1, 0, 0)):
    p = pathops.Path()
    parse_path(d, TransformPen(p.getPen(), t))
    return p


def move(p, x=0, y=0, k=1):
    q = pathops.Path()
    p.draw(TransformPen(q.getPen(), (k, 0, 0, k, x, y)))
    return q


def subtract(a, b):
    return pathops.op(a, b, pathops.PathOp.DIFFERENCE)


def intersect(a, b):
    return pathops.op(a, b, pathops.PathOp.INTERSECTION)


def union(a, b):
    return pathops.op(a, b, pathops.PathOp.UNION)


def rect(x, y, w, h):
    return path(f"M{x} {y}H{x + w}V{y + h}H{x}Z")


def polygon(points):
    return path("M" + "L".join(f"{x} {y}" for x, y in points) + "Z")


def stadium(x, y, w, h):
    r = min(w, h) / 2
    k = r * (1 - 0.5522847498)
    return path(
        f"M{x + r} {y}H{x + w - r}C{x + w - k} {y} {x + w} {y + k} {x + w} {y + r}V{y + h - r}"
        f"C{x + w} {y + h - k} {x + w - k} {y + h} {x + w - r} {y + h}H{x + r}"
        f"C{x + k} {y + h} {x} {y + h - k} {x} {y + h - r}V{y + r}C{x} {y + k} {x + k} {y} {x + r} {y}Z"
    )


def bounds(shape):
    b = [p.bounds for p, _ in shape]
    return min(i[0] for i in b), min(i[1] for i in b), max(i[2] for i in b), max(i[3] for i in b)


def place(shape, x=0, y=0, k=1):
    return [(move(p, x, y, k), role) for p, role in shape]


def origin(shape):
    x, y, _, _ = bounds(shape)
    return place(shape, -x, -y)


def cut_zero(w=ZERO_W, h=ZERO_H, stroke=STROKE, shift=7, gap=9):
    """A zero sliced at ANGLE; the halves slide `shift` along the cut, `gap` apart."""
    ring = subtract(stadium(-w / 2, -h / 2, w, h), stadium(-w / 2 + stroke, -h / 2 + stroke, w - 2 * stroke, h - 2 * stroke))
    a = math.radians(ANGLE)
    along, normal, far = (math.cos(a), -math.sin(a)), (-math.sin(a), -math.cos(a)), 900

    def half(side):
        ox, oy = normal[0] * gap / 2 * side, normal[1] * gap / 2 * side
        p, q = (ox - along[0] * far, oy - along[1] * far), (ox + along[0] * far, oy + along[1] * far)
        n = (normal[0] * far * side, normal[1] * far * side)
        area = polygon([p, q, (q[0] + n[0], q[1] + n[1]), (p[0] + n[0], p[1] + n[1])])
        return move(intersect(ring, area), along[0] * shift * side, along[1] * shift * side)

    return origin([(half(1), "ink"), (half(-1), "accent")])


def one(height, arm=26, stroke=STROKE):
    """The body of the i: a 1 with its arm parallel to the cut. Baseline at y=0."""
    stem = rect(0, -height, stroke, height)
    if not arm:
        return stem
    drop, thick = arm * TAN, stroke * 0.98 / math.cos(math.radians(ANGLE)) * 0.62
    return union(stem, polygon([(0, -height), (stroke / 2, -height), (stroke / 2, thick - height), (0, thick - height), (-arm, thick + drop - height), (-arm, drop - height)]))


def symbol(small=False):
    """i0. The small drawing (under 32 px) drops the arm and opens the gaps."""
    zero = cut_zero(stroke=34, shift=5, gap=15) if small else cut_zero()
    height = bounds(zero)[3]
    stroke, dot, gap, space = (34, 34, 17, 18) if small else (STROKE, 33, 11, 16)
    i = [(one(height - dot - gap, 0 if small else 26, stroke), "ink"), (rect(0, -height, stroke, dot), "accent")]
    return origin(i + place(zero, bounds(i)[2] + space, -height))


_font = None


def glyphs(text, size=200, track=-0.03):
    """Host Grotesk 600, shaped and outlined."""
    global _font
    if _font is None:
        f = instancer.instantiateVariableFont(TTFont(ASSETS / "fonts/host-grotesk-variable.woff2"), {"wght": 600})
        f.flavor = None
        buf = io.BytesIO()
        f.save(buf)
        _font = TTFont(io.BytesIO(buf.getvalue())), hb.Font(hb.Face(buf.getvalue()))
    font, shaper = _font
    k, buf = size / font["head"].unitsPerEm, hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(shaper, buf, {})
    outlines, names, x, out = font.getGlyphSet(), font.getGlyphOrder(), 0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        p = pathops.Path()
        outlines[names[info.codepoint]].draw(TransformPen(p.getPen(glyphSet=outlines), (k, 0, 0, -k, x + pos.x_offset * k, 0)))
        p.simplify(fix_winding=True)
        out.append(p)
        x += pos.x_advance * k + track * size
    return out


def wordmark(dotted_one=False):
    """ianram0s: accent dot on the i, cut zero. dotted_one is the special variation."""
    g = glyphs("ianram0s")
    x0, y0, x1, y1 = g[0].bounds
    split = y0 + (x1 - x0) * 1.12
    dot = intersect(g[0], rect(x0 - 5, y0 - 5, 99, split - y0 + 5))
    body = subtract(g[0], rect(x0 - 5, y0 - 5, 99, split - y0 + 5))
    if dotted_one:
        b, k = body.bounds, (x1 - x0) / STROKE
        body = move(one((b[3] - b[1]) / k), x0, b[3], k)
    z = g[6].bounds
    zero = cut_zero((z[2] - z[0]) * 1.04, (z[3] - z[1]) * 0.985, (z[2] - z[0]) * 0.255, 5, 6.5)
    zb = bounds(zero)
    shape = [(body, "ink"), (dot, "accent")] + [(p, "ink") for n, p in enumerate(g) if n not in (0, 6)]
    return origin(shape + place(zero, (z[0] + z[2] - zb[2]) / 2, (z[1] + z[3] - zb[3]) / 2))


def horizontal():
    name = origin([(p, "ink") for p in glyphs("Ian Ramos")])
    h = bounds(name)[3]
    mark = symbol()
    mark = place(mark, 0, 0, h * 1.4 / bounds(mark)[3])
    _, _, w, mh = bounds(mark)
    return origin(mark + place(name, w + h * 0.45, (mh - h) / 2))


def stacked():
    name = origin([(p, "ink") for p in glyphs("Ian Ramos")])
    _, _, w, h = bounds(name)
    mark = symbol()
    mark = place(mark, 0, 0, h * 2.3 / bounds(mark)[3])
    _, _, mw, mh = bounds(mark)
    return origin(place(mark, (w - mw) / 2) + place(name, 0, mh + h * 0.7))


# ---------------------------------------------------------------- output


def d(p):
    pen = SVGPathPen(None, ntos=lambda v: ("%.2f" % v).rstrip("0").rstrip(".") or "0")
    p.draw(pen)
    return pen.getCommands()


def paths(shape, colors):
    by = {}
    for p, role in shape:
        by.setdefault(colors[role], []).append(d(p))
    return "".join(f'<path fill="{c}" d="{"".join(v)}"/>' for c, v in by.items())


def svg(shape, colors, title="ianram0s"):
    _, _, w, h = bounds(shape)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" role="img" aria-label="{title}">{paths(shape, colors)}</svg>\n'


def tile(size, bg, colors, share, radius=0, shape=None):
    """The symbol centered on a square; share = its width against the square."""
    shape = shape or symbol()
    _, _, w, h = bounds(shape)
    k = size * share / w
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}"><rect width="{size}" height="{size}" rx="{radius}" fill="{bg}"/>'
        f"{paths(place(shape, (size - w * k) / 2, (size - h * k) / 2, k), colors)}</svg>\n"
    )


def favicon():
    """Transparent, and the ink follows the browser theme."""
    shape = symbol(small=True)
    _, _, w, h = bounds(shape)
    side = max(w, h)
    shape = place(shape, (side - w) / 2, (side - h) / 2)
    ink, accent = "".join(d(p) for p, r in shape if r == "ink"), "".join(d(p) for p, r in shape if r == "accent")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {side:.2f} {side:.2f}"><style>.i{{fill:{VOID}}}@media(prefers-color-scheme:dark){{.i{{fill:{FROST}}}}}</style>'
        f'<path class="i" d="{ink}"/><path fill="{EMBER}" d="{accent}"/></svg>\n'
    )


def page_cut(w, h, mark_w, x, y, word=None):
    """The brand's cover: the page itself is cut along the slice of a giant zero."""
    mark = symbol()
    k = mark_w / bounds(mark)[2]
    mark = place(mark, x, y, k)
    upper, lower = mark[-2][0], mark[-1][0]
    a, b = upper.bounds, lower.bounds
    cx, cy = (min(a[0], b[0]) + max(a[2], b[2])) / 2, (min(a[1], b[1]) + max(a[3], b[3])) / 2
    top, bottom = cx + cy / TAN, cx - (h - cy) / TAN
    shape = [(p, r) for p, r in mark[:-1]]
    side = f"{max(w, top):.1f}"
    out = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="{VOID}"/>'
    out += f'<path fill="{EMBER}" d="M{top:.1f} 0H{side}V{h}H{bottom:.1f}Z"/>{paths(shape, COLORS["on-dark"])}<path fill="{VOID}" d="{d(lower)}"/>'
    if word:
        name = wordmark()
        out += paths(place(name, word[0], word[1], word[2] / bounds(name)[2]), COLORS["on-dark"])
    return out + "</svg>\n"


def animated(theme):
    """The symbol assembling once: the halves slide along the cut, the dot lands on the 1."""
    (body, _), (dot, _), (upper, _), (lower, _) = symbol()
    _, _, w, h = bounds(symbol())
    c, pad = COLORS[theme], 40
    x, y = math.cos(math.radians(ANGLE)) * 34, math.sin(math.radians(ANGLE)) * 34
    css = (
        ".u,.l,.d{animation:480ms cubic-bezier(.2,.7,.2,1) both}.u{animation-name:u}.l{animation-name:l}.d{animation-name:d;animation-delay:200ms}"
        f"@keyframes u{{from{{transform:translate({-x:.1f}px,{y:.1f}px);opacity:0}}}}@keyframes l{{from{{transform:translate({x:.1f}px,{-y:.1f}px);opacity:0}}}}"
        "@keyframes d{from{transform:translateY(-34px);opacity:0}}@media(prefers-reduced-motion:reduce){.u,.l,.d{animation:none}}"
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-pad} {-pad} {w + 2 * pad:.2f} {h + 2 * pad:.2f}" role="img" aria-label="i0"><style>{css}</style>'
        f'<path fill="{c["ink"]}" d="{d(body)}"/><path class="d" fill="{c["accent"]}" d="{d(dot)}"/>'
        f'<path class="u" fill="{c["ink"]}" d="{d(upper)}"/><path class="l" fill="{c["accent"]}" d="{d(lower)}"/></svg>\n'
    )


def construction():
    """Guide drawing: the arm of the 1 and the cut of the 0 run at the same angle."""
    shape = symbol()
    _, _, w, h = bounds(shape)
    stem, arm = bounds(shape[:1]), shape[1][0].bounds
    upper, lower = shape[2][0].bounds, shape[3][0].bounds
    cx, cy = (min(upper[0], lower[0]) + max(upper[2], lower[2])) / 2, h / 2
    pad = 36

    def slope(x, y):
        return f"M{x + (y + pad) / TAN:.2f} {-pad}L{x - (h + pad - y) / TAN:.2f} {h + pad}"

    lines = slope(arm[0], stem[1]) + slope(cx, cy) + f"M{-pad} 0H{w + pad:.2f}M{-pad} {h:.2f}H{w + pad:.2f}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-pad} {-pad} {w + 2 * pad:.2f} {h + 2 * pad:.2f}">{paths(shape, COLORS["on-dark"])}'
        f'<path d="{lines}" fill="none" stroke="#9A9EA3" stroke-width=".7" stroke-dasharray="3 2.4"/></svg>\n'
    )


def clear_space(shape):
    """Guide drawing: two dots of free space on every side."""
    _, _, w, h = bounds(shape)
    b = next(p.bounds for p, r in shape if r == "accent")
    dot = b[2] - b[0]
    m = 2 * dot
    boxes = "".join(
        f'<rect x="{x + dot * 0.05:.2f}" y="{y + dot * 0.05:.2f}" width="{dot * 0.9:.2f}" height="{dot * 0.9:.2f}"/>'
        for x, y in ((-m, h / 2 - dot / 2), (-dot, h / 2 - dot / 2), (w, h / 2 - dot / 2), (w + dot, h / 2 - dot / 2), (w / 2 - dot / 2, -m), (w / 2 - dot / 2, -dot), (w / 2 - dot / 2, h), (w / 2 - dot / 2, h + dot))
    )
    line = h / 170
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-m - line:.2f} {-m - line:.2f} {w + 2 * (m + line):.2f} {h + 2 * (m + line):.2f}">'
        f'<g fill="none" stroke="#6E737A" stroke-width="{line:.2f}"><rect x="{-m:.2f}" y="{-m:.2f}" width="{w + 2 * m:.2f}" height="{h + 2 * m:.2f}"/>'
        f'<rect width="{w:.2f}" height="{h:.2f}" stroke-dasharray="{4 * line:.1f} {3 * line:.1f}"/></g><g fill="{EMBER}" fill-opacity=".45">{boxes}</g>{paths(shape, COLORS["on-dark"])}</svg>\n'
    )


def write(file, text):
    file = ASSETS / file
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(text)


def build_svgs():
    sets = {
        "logo/ianram0s": (wordmark(), "ianram0s"),
        "symbol/i0": (symbol(), "i0"),
        "symbol/i0-small": (symbol(small=True), "i0"),
        "lockup/ian-ramos-horizontal": (horizontal(), "Ian Ramos"),
        "lockup/ian-ramos-stacked": (stacked(), "Ian Ramos"),
        "special/ianram0s-dotted-1": (wordmark(dotted_one=True), "ianram0s"),
    }
    for name, (shape, title) in sets.items():
        for variant, colors in COLORS.items():
            write(f"{name}-{variant}.svg", svg(shape, colors, title))
    dark = dict(ink=VOID, accent=VOID)
    write("icons/favicon.svg", favicon())
    write("icons/app-icon.svg", tile(512, EMBER, dark, 0.60))
    write("icons/avatar.svg", tile(1024, VOID, COLORS["on-dark"], 0.56))
    write("icons/avatar-ember.svg", tile(1024, EMBER, dark, 0.56))
    write("motion/i0-build-on-dark.svg", animated("on-dark"))
    write("motion/i0-build-on-light.svg", animated("on-light"))
    write("cut/cut-16x9.svg", page_cut(1600, 900, 640, 850, 160))
    write("guide/construction.svg", construction())
    write("guide/clear-space-symbol.svg", clear_space(symbol()))
    write("guide/clear-space-name.svg", clear_space(wordmark()))
    write("cut/cut-a4.svg", page_cut(794, 1123, 600, 72, 500))
    write("cut/cut-square.svg", page_cut(1080, 1080, 760, 110, 200))
    write("social/og-image.svg", page_cut(1200, 630, 500, 330, 110, (64, 56, 230)))
    write("social/linkedin-banner.svg", page_cut(1584, 396, 320, 800, 50, (64, 52, 260)))
    return sets


def build_pngs(sets):
    from PIL import Image

    jobs = []
    for name, (shape, _) in sets.items():
        if name.endswith("small"):
            continue
        _, _, w, h = bounds(shape)
        width = 1024 if name.startswith("symbol") else 1600
        for variant in COLORS:
            jobs.append((f"{name}-{variant}.svg", f"png/{pathlib.Path(name).name}-{variant}-{width}.png", width, round(width * h / w)))
    jobs += [("icons/app-icon.svg", f"icons/{n}.png", s, s) for n, s in (("apple-touch-icon", 180), ("icon-192", 192), ("icon-512", 512))]
    jobs += [("icons/avatar.svg", "icons/avatar.png", 1024, 1024), ("icons/avatar-ember.svg", "icons/avatar-ember.png", 1024, 1024)]
    jobs += [("social/og-image.svg", "social/og-image.png", 1200, 630), ("social/linkedin-banner.svg", "social/linkedin-banner.png", 1584, 396)]
    with tempfile.TemporaryDirectory() as tmp:
        def job(n):
            src, out, w, h = jobs[n]
            page = pathlib.Path(tmp) / f"{n}.html"
            page.write_text(f'<body style="margin:0"><img src="{(ASSETS / src).as_uri()}" style="display:block;width:{w}px;height:{h}px">')
            (ASSETS / out).parent.mkdir(parents=True, exist_ok=True)
            render.png(page, ASSETS / out, w, h)

        def ico(size):
            r = max(2, round(size * 0.16))
            page, out = pathlib.Path(tmp) / f"ico{size}.html", pathlib.Path(tmp) / f"ico{size}.png"
            page.write_text(f'<body style="margin:0">{tile(size, VOID, COLORS["on-dark"], 0.8, r, symbol(small=True) if size < 32 else None)}'.replace("<svg ", '<svg style="display:block" '))
            render.png(page, out, size, size)
            return Image.open(out).convert("RGBA")

        with ThreadPoolExecutor(4) as pool:
            list(pool.map(job, range(len(jobs))))
            images = list(pool.map(ico, (48, 32, 16)))
        images[0].save(ASSETS / "icons/favicon.ico", sizes=[(48, 48), (32, 32), (16, 16)], append_images=images[1:])
    return len(jobs) + 1


if __name__ == "__main__":
    made = build_svgs()
    print("svg:", len(list(ASSETS.rglob("*.svg"))))
    if "--svg" not in sys.argv:
        print("png and ico:", build_pngs(made))
