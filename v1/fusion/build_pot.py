"""Margarita y Don Jose: a small cactus pot shaped as a hugging couple, with a flower saucer.

Frame: x to the right seen from the front, the front looks towards -y, z up from the bed. Main sizes are
User Parameters; the faces, the flower, the hat and the letters are drawn at fixed sizes by this script.
    import build_pot as b; W = b.build(); print(b.checks(W)); b.export(W)
"""
import importlib
import math
import os
import sys

import adsk.core
import adsk.fusion

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import pot_lib as lib
from pot_lib import VI, bbox_mm, line_along, near

TEXT, FONT, TEXT_W = "Margarita y Don Jos\u00e9", "Arial Rounded MT Bold", 86.0
PARAMS = [(n, e, "mm", c) for n, e, c in (
    ("head_w", "52 mm", "width of one head"), ("head_d", "52 mm", "depth of the pot"), ("pot_h", "63 mm", "height of the pot"),
    ("head_r", "13 mm", "corner radius of a head"), ("hug", "5 mm", "how much the two heads overlap"),
    ("wall", "2.8 mm", "wall"), ("floor_thk", "2.6 mm", "floor"), ("drain_d", "6 mm", "drain holes"),
    ("flute_d", "2.2 mm", "cactus grooves on the sides and the back"),
    ("sign_out", "5 mm", "how far the sign stands in front of the heads"), ("sign_h", "22.5 mm", "height of the sign"),
    ("sign_w", "93 mm", "width of the sign"), ("text_out", "0.9 mm", "how far the letters stand out"),
    ("saucer_h", "8 mm", "height of the saucer"), ("saucer_wall", "1.8 mm", "wall and floor of the saucer"),
    ("rib_h", "2.4 mm", "ribs that hold the pot above the water"),
    ("head_x", "(head_w - hug) / 2", "derived: centre of a head"), ("front", "-head_d / 2", "derived: front plane"))]
COLOURS = {"clay": (222, 140, 104), "dark": (62, 42, 36), "white": (250, 248, 242), "yellow": (250, 196, 40),
           "pink": (232, 92, 104), "cream": (250, 236, 210), "green": (96, 150, 92), "soil": (92, 66, 50)}
P3 = adsk.core.Point3D.create


class Kit:
    pass


# -- drawing at fixed sizes (mm) in a sketch of pot_lib --------------------------------------------
def pt(sk, a, b):
    c = [0.0, 0.0]
    c[sk.ma[0]], c[sk.mb[0]] = sk.ma[1] * a / 10.0, sk.mb[1] * b / 10.0
    return P3(c[0], c[1], 0)


def loop(sk, segs):
    """Closed outline from ('L', p0, p1) and ('A', p0, through, p1) pieces that follow each other."""
    cs = sk.sk.sketchCurves
    first = last = None
    for i, s in enumerate(segs):
        p0 = last if last is not None else pt(sk, *s[1])
        end = first if (i == len(segs) - 1 and first is not None) else pt(sk, *s[-1])
        if s[0] == "L":
            e = cs.sketchLines.addByTwoPoints(p0, end)
        else:
            e = cs.sketchArcs.addByThreePoints(p0, pt(sk, *s[2]), end)
        t0, t1 = pt(sk, *s[1]), pt(sk, *s[-1])
        a, b = e.startSketchPoint, e.endSketchPoint
        if a.geometry.distanceTo(t0) > b.geometry.distanceTo(t0):       # arcs always run anticlockwise
            a, b = b, a
        if first is None:
            first = a
        last = b


def disc(sk, a, b, r, rb=None):
    if rb is None:
        sk.sk.sketchCurves.sketchCircles.addByCenterRadius(pt(sk, a, b), r / 10.0)
    else:
        sk.sk.sketchCurves.sketchEllipses.add(pt(sk, a, b), pt(sk, a + r, b), pt(sk, a, b + rb))


def stroke(sk, p0, p1, w):
    """A straight stroke with round ends, w wide."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    n = math.hypot(dx, dy)
    ux, uy, h = dx / n, dy / n, w / 2.0
    a, b = (p0[0] - uy * h, p0[1] + ux * h), (p1[0] - uy * h, p1[1] + ux * h)
    c, d = (p1[0] + uy * h, p1[1] - ux * h), (p0[0] + uy * h, p0[1] - ux * h)
    loop(sk, [("L", a, b), ("A", b, (p1[0] + ux * h, p1[1] + uy * h), c), ("L", c, d), ("A", d, (p0[0] - ux * h, p0[1] - uy * h), a)])


def arc_stroke(sk, c, r, a0, a1, w):
    """An arc-shaped stroke with round ends: centre, radius, start and end angle (deg), width."""
    def at(rad, deg, o=c):
        return (o[0] + rad * math.cos(math.radians(deg)), o[1] + rad * math.sin(math.radians(deg)))
    m, h = (a0 + a1) / 2.0, w / 2.0
    s = 1 if a1 > a0 else -1
    e1, e0 = at(r, a1), at(r, a0)
    loop(sk, [("A", at(r + h, a0), at(r + h, m), at(r + h, a1)), ("A", at(r + h, a1), at(h, a1 + s * 90, e1), at(r - h, a1)),
              ("A", at(r - h, a1), at(r - h, m), at(r - h, a0)), ("A", at(r - h, a0), at(h, a0 - s * 90, e0), at(r + h, a0))])


def petals(sk, centres, r):
    """Outline of a ring of overlapping circles: the outer scallops only."""
    n = len(centres)
    gx, gy = sum(c[0] for c in centres) / n, sum(c[1] for c in centres) / n
    cut = []
    for i in range(n):
        (x0, y0), (x1, y1) = centres[i], centres[(i + 1) % n]
        mx, my, d = (x0 + x1) / 2, (y0 + y1) / 2, math.hypot(x1 - x0, y1 - y0)
        h = math.sqrt(r * r - d * d / 4)
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        q = max(((mx + s * h * nx, my + s * h * ny) for s in (1, -1)), key=lambda p: math.hypot(p[0] - gx, p[1] - gy))
        cut.append(q)
    segs = []
    for i in range(n):
        a, b, c = cut[i - 1], cut[i], centres[i]
        vx, vy = (a[0] + b[0]) / 2 - c[0], (a[1] + b[1]) / 2 - c[1]
        k = math.hypot(vx, vy)
        if vx * (c[0] - gx) + vy * (c[1] - gy) < 0:
            vx, vy = -vx, -vy
        segs.append(("A", a, (c[0] + r * vx / k, c[1] + r * vy / k), b))
    loop(sk, segs)


def heart(sk, x, z, s):
    q = s / math.sqrt(2)
    k = q / 2 + s / 2 * math.sqrt(0.5)
    loop(sk, [("L", (x, z), (x + q, z + q)), ("A", (x + q, z + q), (x + k, z + 1.5 * q + (k - q / 2)), (x, z + 2 * q)),
              ("A", (x, z + 2 * q), (x - k, z + 1.5 * q + (k - q / 2)), (x - q, z + q)), ("L", (x - q, z + q), (x, z))])


# -- letters: Fusion's own glyph outlines, regions picked by the font's winding rule ----------------
def _strokes(g):
    ev = g.evaluator
    _, t0, t1 = ev.getParameterExtents()
    _, pts = ev.getStrokes(t0, t1, 0.0005)
    return [(p.x, p.y) for p in pts]


def _winding(polys, x, y):
    n = 0
    for l in polys:
        for (xa, ya), (xb, yb) in zip(l, l[1:]):
            if (ya > y) != (yb > y) and xa + (y - ya) * (xb - xa) / (yb - ya) > x:
                n += 1 if yb > ya else -1
    return n


def _inside(prof):
    loops = [_strokes(pc.geometry) for lp in prof.profileLoops for pc in lp.profileCurves]
    ys = [p[1] for l in loops for p in l]
    best = (0, None)
    for k in range(1, 8):
        y = min(ys) + (max(ys) - min(ys)) * (k / 8.0 + 0.00137)
        xs = sorted(xa + (y - ya) * (xb - xa) / (yb - ya) for l in loops for (xa, ya), (xb, yb) in zip(l, l[1:]) if (ya > y) != (yb > y))
        for xa, xb in zip(xs[0::2], xs[1::2]):
            if xb - xa > best[0]:
                best = (xb - xa, ((xa + xb) / 2, y))
    return best[1]


def letters(sk, text, width, x, z):
    """Draw `text` `width` mm wide, centred on (x, z), readable from the front (-y).
    Returns the filled profiles and the height of the capitals and tails together."""
    s = sk.sk

    def outline(h):
        inp = s.sketchTexts.createInput3("'%s'" % text, VI("%.5f mm" % h))
        inp.fontName = FONT
        inp.setAsMultiLine(P3(0, 0, 0), P3(60, 5, 0), adsk.core.HorizontalAlignments.LeftHorizontalAlignment,
                           adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
        t = s.sketchTexts.add(inp)
        cu = [c.copy() for c in t.asCurves()]
        t.deleteMe()
        q = [p for c in cu for p in _strokes(c)]
        return cu, min(p[0] for p in q), max(p[0] for p in q), min(p[1] for p in q), max(p[1] for p in q)
    _, a0, a1, _, _ = outline(10.0)
    h = width / ((a1 - a0) * 10) * 10.0
    cu, x0, x1, y0, y1 = outline(h)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    o, ex, ey = (pt(sk, x - mx * 10, z - my * 10), pt(sk, x - mx * 10 + 10, z - my * 10), pt(sk, x - mx * 10, z - my * 10 + 10))
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(o, o.vectorTo(ex), o.vectorTo(ey), adsk.core.Vector3D.create(0, 0, 1))
    out = []
    s.isComputeDeferred = True
    for c in cu:
        c.transformBy(m)
        if isinstance(c, adsk.core.Line3D):
            s.sketchCurves.sketchLines.addByTwoPoints(c.startPoint, c.endPoint)
        else:
            s.sketchCurves.sketchFittedSplines.addByNurbsCurve(c)
        out.append(_strokes(c))
    s.isComputeDeferred = False
    coll = adsk.core.ObjectCollection.create()
    for i in range(s.profiles.count):
        pr = s.profiles.item(i)
        if _winding(out, *_inside(pr)) != 0:
            coll.add(pr)
    return coll, h, (y1 - y0) * 10


# -- parts ----------------------------------------------------------------------------------------
def pot(P, W):
    mm = P.mm
    hx, fr, hd, hr, ph = mm("head_x"), mm("front"), mm("head_d") / 2, mm("head_r"), mm("pot_h")
    ink = W.ink = []            # (feature, colour) for the preview
    W.bevels = {}

    def front(name, draw, out, colour, back="0 mm", start="front", op="join", soft=None):
        """Draw on the front and extrude `out` towards the viewer (and `back` into the pot). `soft`
        bevels the front edge at 45 degrees: a puffy look, and the underside prints without support."""
        sk = P.sketch("XZ", name + " sketch")
        draw(sk)
        f = P.extrude(sk, "%s + %s" % (out, back), -1, "new" if soft else op, start="%s + %s" % (start, back), name=name)
        if not soft:
            ink.append((f, colour))
            return f
        # bevelled while it is still a loose body, then joined: the bevel never meets the pot
        plane = min(bbox_mm(b)[1] for b in f.bodies)
        loose = list(f.bodies)
        for b in loose:
            edges = P.edges(lambda e: near(bbox_mm(e)[1], plane) and near(bbox_mm(e)[4], plane), body=b)
            for k in (1.0, 0.75, 0.55, 0.4):            # thin tips take a smaller bevel
                try:
                    P.chamfer(edges, "%s * %g" % (soft, k), name=name + " bevel")
                    W.bevels[name] = "%g x %s" % (k, soft)
                    break
                except RuntimeError:
                    W.bevels[name] = "none"
        for b in loose:
            for fc in b.faces:
                fc.appearance = appearance(W, colour)
        P.combine(P.body, loose, "join", name="Join " + name.lower())
        return f

    # 1. two heads that hug, soft rim
    for s, n in ((-1, "Margarita"), (1, "Don Jose")):
        x0, x1 = "%d * head_x - head_w / 2" % s, "%d * head_x + head_w / 2" % s
        f = P.box("XY", x0, x1, "-head_d / 2", "head_d / 2", "pot_h", 1, "new", start="0 mm", name="Head " + n)
        b = f.bodies.item(0)
        P.fillet(P.edges(lambda e: line_along(e, "Z"), body=b), "head_r", name="Round head " + n)
        if s < 0:
            P.body = b
        else:
            P.combine(P.body, [b], "join", name="Hug")
    P.body.name = "maceta"
    P.fillet(P.edges(lambda e: near(bbox_mm(e)[2], ph) and near(bbox_mm(e)[5], ph)), "1.2 mm", name="Soft rim")
    P.chamfer(P.edges(lambda e: near(bbox_mm(e)[2], 0) and near(bbox_mm(e)[5], 0)), "0.8 mm", name="Bed edge")
    # 2. cactus grooves on the sides and the back (they also hide the seam)
    sk = P.sketch("XY", "Cactus grooves sketch")
    r = mm("flute_d") / 2
    flat = mm("head_w") / 2 - hr
    for s in (-1, 1):
        for k in range(-2, 3):
            disc(sk, s * (hx + mm("head_w") / 2), k * (hd - hr) / 2, r)
            disc(sk, s * hx + k * flat / 2, hd, r)
        for deg in (30, 60):
            t = math.radians(deg)
            disc(sk, s * (hx + flat + hr * math.cos(t)), hd - hr + hr * math.sin(t), r)
        disc(sk, s * (hx - flat - hr * math.cos(math.radians(60))), hd - hr + hr * math.sin(math.radians(60)), r)
    P.extrude(sk, "pot_h", 1, "cut", start="0 mm", name="Cactus grooves")
    # 3. the sign they hold, standing on the bed
    f = P.box("XZ", "-sign_w / 2", "sign_w / 2", "0 mm", "sign_h", "sign_out + 14 mm", 1, "new", start="front - sign_out", name="Sign")
    sg = f.bodies.item(0)
    sw, sh = mm("sign_w") / 2, mm("sign_h")
    P.fillet(P.edges(lambda e: line_along(e, "Y") and near(abs(bbox_mm(e)[0]), sw) and near(bbox_mm(e)[2], sh), body=sg), "4 mm", name="Sign corners")
    yf = fr - mm("sign_out")
    P.fillet(P.edges(lambda e: near(bbox_mm(e)[1], yf) and near(bbox_mm(e)[4], yf) and bbox_mm(e)[5] > 0.1, body=sg), "0.8 mm", name="Sign soft edge")
    P.combine(P.body, [sg], "join", name="Join sign")
    # 4. heart between them: its point rises at 45 degrees from the sign
    front("Heart", lambda k: heart(k, 0.0, sh - 1.0, 8.2), "3.4 mm", "pink", back="13 mm", soft="1.2 mm")
    # 5. what rises above the rim: her daisy and his hat
    mx, jx = -hx, hx
    dx, dz = mx - 12.5, 58.5
    ring = [(dx + 5.6 * math.cos(math.radians(22.5 + 45 * i)), dz + 5.6 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    front("Daisy petals", lambda k: petals(k, ring, 3.1), "1.8 mm", "white", back="9 mm", soft="0.8 mm")
    front("Daisy centre", lambda k: disc(k, dx, dz, 3.1), "3.2 mm", "yellow", soft="0.9 mm")

    def crown(k):
        loop(k, [("L", (jx - 8.2, 58.0), (jx + 8.2, 58.0)), ("L", (jx + 8.2, 58.0), (jx + 7.4, 67.0)),
                 ("A", (jx + 7.4, 67.0), (jx + 6.3, 69.9), (jx + 3.6, 71.0)), ("A", (jx + 3.6, 71.0), (jx, 69.9), (jx - 3.6, 71.0)),
                 ("A", (jx - 3.6, 71.0), (jx - 6.3, 69.9), (jx - 7.4, 67.0)), ("L", (jx - 7.4, 67.0), (jx - 8.2, 58.0))])
    front("Hat crown", crown, "1.4 mm", "dark", back="9 mm", soft="0.6 mm")
    front("Hat brim", lambda k: stroke(k, (jx - 12.2, 58.6), (jx + 12.2, 58.6), 3.8), "2.4 mm", "dark", back="9 mm", soft="1.6 mm")
    front("Hat band", lambda k: loop(k, [("L", (jx - 7.9, 60.8), (jx + 7.9, 60.8)), ("L", (jx + 7.9, 60.8), (jx + 7.7, 63.4)),
                                         ("L", (jx + 7.7, 63.4), (jx - 7.7, 63.4)), ("L", (jx - 7.7, 63.4), (jx - 7.9, 60.8))]), "2 mm", "pink")
    # 6. room for the cactus, one shared space, and the drain
    for s in (-1, 1):
        x0, x1 = "%d * head_x - head_w / 2 + wall" % s, "%d * head_x + head_w / 2 - wall" % s
        f = P.box("XY", x0, x1, "-head_d / 2 + wall", "head_d / 2 - wall", "pot_h + 20 mm", 1, "new", start="floor_thk", name="Room")
        b = f.bodies.item(0)
        P.fillet(P.edges(lambda e: line_along(e, "Z"), body=b), "head_r - wall", name="Room corners")
        P.combine(P.body, [b], "cut", name="Hollow")
    P.box("XY", "-12 mm", "12 mm", "-15.5 mm", "15.5 mm", "pot_h + 20 mm", 1, "cut", start="floor_thk", name="Shared room")
    sk = P.sketch("XY", "Drain sketch")
    for x in ("-head_x", "head_x"):
        for y in ("-5 mm", "5 mm"):
            sk.circle(x + " %s 6 mm" % ("+" if y[0] == "-" else "-"), y, "drain_d")
    sk.circle("0 mm", "0 mm", "drain_d")
    P.extrude(sk, "floor_thk", 1, "cut", start="0 mm", name="Drain")
    # 7. faces
    ez, jz = 44.0, 46.5
    front("Eyes", lambda k: [disc(k, c + s * 7.4, z, 2.6, 3.3) for c, z in ((mx, ez), (jx, jz)) for s in (-1, 1)], "1.3 mm", "dark", soft="0.6 mm")
    front("Eye sparkle", lambda k: [disc(k, c + s * 7.4 + 0.8, z + 1.2, 0.85) for c, z in ((mx, ez), (jx, jz)) for s in (-1, 1)],
          "0.7 mm", "white", start="front - 1.3 mm + 0.7 mm", op="cut")

    def lashes(k):
        for s in (-1, 1):
            for a, l in ((28, 2.4), (62, 2.4)):
                t = math.radians(a)
                x, z = mx + s * (7.4 + 2.5 * math.cos(t)), ez + 3.1 * math.sin(t)
                stroke(k, (x, z), (x + s * l * math.cos(t), z + l * math.sin(t)), 1.0)
    front("Lashes", lashes, "0.9 mm", "dark")
    front("Cheeks", lambda k: [disc(k, mx + s * 10.6, 37.9, 2.3, 1.7) for s in (-1, 1)], "0.6 mm", "pink")
    front("Smile", lambda k: arc_stroke(k, (mx, 40.7), 3.6, 205, 335, 1.4), "0.9 mm", "dark")
    front("Eyebrows", lambda k: [arc_stroke(k, (jx + s * 7.4, 46.6), 6.2, 58, 122, 1.7) for s in (-1, 1)], "1.2 mm", "dark", soft="0.5 mm")
    front("Nose", lambda k: disc(k, jx, 42.6, 2.3, 1.8), "2 mm", "clay", soft="1.1 mm")

    def moustache(k):
        half = [(0, 36.6), (3.4, 37.6), (7.0, 35.8), (9.3, 35.5), (10.5, 37.0), (11.9, 37.7), (12.9, 36.2), (11.6, 33.0), (8.0, 31.2),
                (3.8, 31.9), (0, 33.9)]
        pts = half + [(-x, z) for x, z in reversed(half[1:-1])]
        c = adsk.core.ObjectCollection.create()
        for x, z in pts:
            c.add(pt(k, jx + x, z + 3.0))
        k.sk.sketchCurves.sketchFittedSplines.add(c).isClosed = True
    front("Moustache", moustache, "1.7 mm", "dark", soft="0.7 mm")
    # 8. hands over the top edge of the sign
    hands = [c + s * 13.2 for c in (mx, jx) for s in (-1, 1)]
    front("Hands", lambda k: [stroke(k, (x, 20.9), (x, 22.9), 7.0) for x in hands], "1.6 mm", "clay", back="sign_out + 1 mm",
          start="front - sign_out", soft="1.1 mm")
    front("Fingers", lambda k: [stroke(k, (x + d, 18.5), (x + d, 20.5), 0.7) for x in hands for d in (-1.3, 1.3)], "0.7 mm", "clay",
          start="front - sign_out - 1.6 mm + 0.7 mm", op="cut")
    P.chamfer(P.edges(lambda e: near(bbox_mm(e)[1], yf) and near(bbox_mm(e)[4], yf) and near(bbox_mm(e)[5], 0)), "0.6 mm", name="Sign bed edge")
    # 9. their names
    sk = P.sketch("XZ", "Names sketch")
    prof, cap, tall = letters(sk, TEXT, TEXT_W, 0.0, 10.4)
    W.text = (cap, tall, prof.count)
    ink.append((P.extrude(sk, "text_out", -1, "join", start="front - sign_out", name="Names", profiles=prof), "dark"))


def saucer(P, W):
    """A flower with 22 petals round the pot; two ribs hold the pot above the water."""
    mm = P.mm
    hx = mm("head_x + head_w / 2")
    y0, y1 = mm("front - sign_out"), mm("head_d / 2")
    cy, hy, rc = (y0 + y1) / 2, (y1 - y0) / 2 + 1.5, 14.0
    hx += 1.5
    a, b = hx - rc, hy - rc
    per = 4 * a + 4 * b + 2 * math.pi * rc

    def along(s):
        s %= per
        for kind, n in (("b", b), ("c0", math.pi * rc / 2), ("t", 2 * a), ("c1", math.pi * rc / 2), ("l", 2 * b), ("c2", math.pi * rc / 2),
                        ("d", 2 * a), ("c3", math.pi * rc / 2), ("b2", b)):
            if s <= n:
                break
            s -= n
        if kind == "b":
            return hx, s
        if kind == "b2":
            return hx, -b + s
        if kind == "t":
            return a - s, hy
        if kind == "l":
            return -hx, b - s
        if kind == "d":
            return -a + s, -hy
        i = int(kind[1])
        t = s / rc + i * math.pi / 2
        ox, oy = ((a, b), (-a, b), (-a, -b), (a, -b))[i]
        return ox + rc * math.cos(t), oy + rc * math.sin(t)
    n = 22
    cs = [along(per * i / n) for i in range(n)]
    sk = P.sketch("XY", "Petals sketch")
    petals(sk, [(x, y + cy) for x, y in cs], 10.0)
    P.extrude(sk, "saucer_h", 1, "new", start="0 mm", name="Petals")
    P.body.name = "platico"
    P.chamfer(P.edges(lambda e: near(bbox_mm(e)[2], 0) and near(bbox_mm(e)[5], 0)), "1 mm", name="Bed edge")
    sk = P.sketch("XY", "Inside petals sketch")
    petals(sk, [(x, y + cy) for x, y in cs], 10.0 - mm("saucer_wall"))
    P.extrude(sk, "saucer_h", 1, "cut", start="saucer_wall", name="Hollow petals")
    for y in (-19.0, 13.0):
        P.box("XY", "-38 mm", "38 mm", "%g mm" % (y - 1.2), "%g mm" % (y + 1.2), "rib_h", 1, "join", start="saucer_wall", name="Rib")


def cactus(P, W):
    """Preview only: a round cactus with a flower."""
    tm = adsk.fusion.TemporaryBRepManager.get()
    U = adsk.fusion.BooleanTypes.UnionBooleanType
    c = tm.createCylinderOrCone(P3(0, 0, 4.6), 1.3, P3(0, 0, 7.6), 1.1)
    for i in range(11):                      # ribs: a ring of round-topped columns
        x, y = 1.18 * math.cos(2 * math.pi * i / 11), 1.18 * math.sin(2 * math.pi * i / 11)
        tm.booleanOperation(c, tm.createCylinderOrCone(P3(x, y, 4.6), 0.76, P3(x, y, 7.4), 0.76), U)
        tm.booleanOperation(c, tm.createSphere(P3(x, y, 7.4), 0.76), U)
    bf = P.c.features.baseFeatures.add()
    bf.startEdit()
    P.c.bRepBodies.add(c, bf)
    bf.finishEdit()
    P.body = P.c.bRepBodies.item(0)
    P.body.name = "cactus"
    sk = P.sketch("XY", "Flower sketch")
    petals(sk, [(4.2 * math.cos(2 * math.pi * i / 6), 4.2 * math.sin(2 * math.pi * i / 6)) for i in range(6)], 2.9)
    f = P.extrude(sk, "6 mm", 1, "join", start="76 mm", name="Flower")
    sk = P.sketch("XY", "Flower heart sketch")
    disc(sk, 0, 0, 2.4)
    g = P.extrude(sk, "1.4 mm", 1, "join", start="82 mm", name="Flower heart")
    W.cactus_ink = [(f, "pink"), (g, "yellow")]


def soil(P, W):
    """Preview only."""
    for s in (-1, 1):
        f = P.box("XY", "%d * head_x - head_w / 2 + wall + 0.1 mm" % s, "%d * head_x + head_w / 2 - wall - 0.1 mm" % s,
                  "-head_d / 2 + wall + 0.1 mm", "head_d / 2 - wall - 0.1 mm", "4 mm", 1, "new", start="49 mm", name="Soil")
        b = f.bodies.item(0)
        P.fillet(P.edges(lambda e: line_along(e, "Z"), body=b), "head_r - wall", name="Soil corners")
        if s < 0:
            P.body = b
    mid = P.box("XY", "-11.9 mm", "11.9 mm", "-15.4 mm", "15.4 mm", "4 mm", 1, "new", start="49 mm", name="Soil middle").bodies.item(0)
    P.combine(P.body, [b for b in P.c.bRepBodies if b != P.body], "join", name="Join soil")
    P.body.name = "tierra"


def appearance(W, name):
    nm = "Pot " + name
    try:
        a = W.d.appearances.itemByName(nm)
    except RuntimeError:
        a = None
    if a:
        return a
    for lb in adsk.core.Application.get().materialLibraries:
        try:
            base = lb.appearances.itemByName("Plastic - Matte (White)")
        except RuntimeError:
            continue
        if base:
            break
    a = W.d.appearances.addByCopy(base, nm)
    for p in a.appearanceProperties:
        if isinstance(p, adsk.core.ColorProperty) and p.id in ("opaque_albedo", "generic_diffuse"):
            p.value = adsk.core.Color.create(*(COLOURS[name] + (255,)))
    return a


def start():
    app = adsk.core.Application.get()
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    W = Kit()
    W.d = adsk.fusion.Design.cast(app.activeProduct)
    W.d.designType = adsk.fusion.DesignTypes.ParametricDesignType
    W.root = W.d.rootComponent
    lib.set_params(W.d, PARAMS)
    W.d.computeAll()
    W.comp = {}
    return W


def add(W, name, fn, z=0.0):
    m = adsk.core.Matrix3D.create()
    m.translation = adsk.core.Vector3D.create(0, 0, z / 10.0)
    occ = W.root.occurrences.addNewComponent(m)
    occ.component.name = name
    P = lib.Part(W.d, occ)
    fn(P, W)
    W.comp[name] = P
    return P


def build():
    W = start()
    lift = 4.2         # floor of the saucer plus its ribs
    add(W, "maceta", pot, lift)
    add(W, "platico", saucer)
    add(W, "cactus (solo muestra)", cactus, lift)
    add(W, "tierra (solo muestra)", soil, lift)
    paint(W)
    return W


def paint(W):
    """Preview colours only; the pot prints in one filament."""
    for name, col in (("maceta", "cream"), ("platico", "white"), ("cactus (solo muestra)", "green"), ("tierra (solo muestra)", "soil")):
        if name in W.comp:
            for b in W.comp[name].c.bRepBodies:
                b.appearance = appearance(W, col)
    for f, col in W.ink + getattr(W, "cactus_ink", []):
        for fc in f.faces:
            fc.appearance = appearance(W, col)


PRINTED = ("maceta", "platico")


def checks(W):
    log = ["unhealthy features: %s" % ([(t.name, t.errorOrWarningMessage) for t in W.d.timeline if t.healthState != 0] or "none")]
    for n in PRINTED:
        b = W.comp[n].c.bRepBodies.item(0)
        bb = bbox_mm(b)
        log.append("%s: %d body, %.1f x %.1f x %.1f mm, %.1f cm3" % (n, W.comp[n].c.bRepBodies.count, bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2], b.volume))
    tm = adsk.fusion.TemporaryBRepManager.get()
    a, s = tm.copy(W.comp["maceta"].c.bRepBodies.item(0)), tm.copy(W.comp["platico"].c.bRepBodies.item(0))
    m = adsk.core.Matrix3D.create()
    m.translation = adsk.core.Vector3D.create(0, 0, 0.42 + 0.001)
    tm.transform(a, m)
    x = tm.copy(a)
    tm.booleanOperation(x, s, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    log.append("overlap of pot and saucer: %.3f mm3" % (x.volume * 1000 if x.faces.count else 0.0))
    m.translation = adsk.core.Vector3D.create(0, 0, 0.35)      # lifted off the ribs: what is left is the gap to the petals
    tm.transform(a, m)
    log.append("smallest gap from the pot to the petals: %.2f mm" % (adsk.core.Application.get().measureManager.measureMinimumDistance(a, s).value * 10))
    log.append("bevels: %s" % W.bevels)
    log.append("letters: capitals %.1f mm, %d shapes" % (W.text[0], W.text[2]))
    return "\n".join(log)


def export(W):
    """STL (as printed, on z = 0), STEP and the Fusion archive."""
    cad = os.path.dirname(HERE)
    for d in ("stl", "step", "model"):
        os.makedirs(os.path.join(cad, d), exist_ok=True)
    em = W.d.exportManager
    for n in PRINTED:
        o = em.createSTLExportOptions(W.comp[n].c.bRepBodies.item(0), os.path.join(cad, "stl", n + ".stl"))
        o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        o.isBinaryFormat = True
        em.execute(o)
        em.execute(em.createSTEPExportOptions(os.path.join(cad, "step", n + ".step"), W.comp[n].c))
    em.execute(em.createFusionArchiveExportOptions(os.path.join(cad, "model", "margarita-y-don-jose.f3d")))


def view(name, eye, target=(0, 0, 4.2), size=(1500, 1200), room=1.18):
    vp = adsk.core.Application.get().activeViewport
    c = vp.camera
    c.isSmoothTransition = False
    c.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
    c.target, c.eye, c.upVector = P3(*target), P3(*eye), adsk.core.Vector3D.create(0, 0, 1)
    vp.camera = c
    vp.fit()
    c = vp.camera
    c.isSmoothTransition = False
    v = c.target.vectorTo(c.eye)
    v.scaleBy(room)
    e = c.target.copy()
    e.translateBy(v)
    c.eye = e
    vp.camera = c
    vp.refresh()
    if name:
        out = os.path.join(os.path.dirname(HERE), "renders")
        os.makedirs(out, exist_ok=True)
        vp.saveAsImageFile(os.path.join(out, name + ".png"), *size)
