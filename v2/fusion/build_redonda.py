"""Margarita y Don José, round version for one colour (black PETG): everything reads by relief.

A tapered pot: mouth radius 50 mm, base perimeter 240 mm, 85 mm high (all outside sizes). Seen from the
front (-y): her face on the left, his on the right, a heart between them. Cactus flutes run all round
behind the smooth faces, so these stand out black on black; the names sit on a smooth band below. Each detail is drawn flat, cut to a skin parallel to the cone, so its relief is
even, bevelled at 45 degrees and turned to its place.
    import build_redonda as r; W = r.build(); print(r.checks(W)); r.export(W)
"""
import math
import os
import sys

import adsk.core
import adsk.fusion

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
V1 = os.path.join(os.path.dirname(OUT), "v1", "fusion")
if V1 not in sys.path:
    sys.path.insert(0, V1)
import build_pot as v1
import pot_lib as lib
from build_pot import FONT, P3, _inside, _strokes, _winding, arc_stroke, disc, heart, loop, petals, pt, stroke
from pot_lib import VI, bbox_mm, near

PARAMS = [(n, e, "mm", c) for n, e, c in (
    ("mouth_r", "50 mm", "outside radius at the mouth"), ("base_perimeter", "240 mm", "outside perimeter at the base"),
    ("pot_h", "85 mm", "height"), ("wall", "3.4 mm", "wall"), ("floor_thk", "3 mm", "floor"), ("drain_d", "7 mm", "drain holes"),
    ("saucer_h", "8 mm", "height of the saucer"), ("saucer_wall", "1.8 mm", "wall and floor of the saucer"),
    ("rib_h", "2.4 mm", "ribs that hold the pot above the water"),
    ("base_r", "base_perimeter / (2 * PI)", "derived: outside radius at the base"))]
FACE = 30.0             # degrees from the front to each face
FLUTES, FLUTE_Z0, FLUTE_Z1, FLUTE_DEEP = 72, 24.0, 79.5, 0.9
# suggested touches of acrylic; everything else stays black
PAINT = {"Daisy petals": "white", "Daisy centre": "yellow", "Heart": "pink", "Name Margarita": "white", "Name y": "white",
         "Name Don Jose": "white", "Accent": "white"}


def pot(P, W):
    mm = P.mm
    rb, rt, H = mm("base_r"), mm("mouth_r"), mm("pot_h")
    W.bevels = {}

    def radius(z):
        return rb + (rt - rb) * z / H

    def cone(name, off, z0, z1, op="new"):
        """Solid of revolution inside the cone moved out by `off` mm (an expression)."""
        sk = P.sketch("XZ", name + " sketch")
        r = "base_r + (mouth_r - base_r) * (%s) / pot_h + (%s)"
        sk.poly([("0 mm", z0), (r % (z0, off), z0), (r % (z1, off), z1), ("0 mm", z1)])
        inp = P.c.features.revolveFeatures.createInput(sk.profiles(), P.c.zConstructionAxis, lib.OPS[op])
        inp.setAngleExtent(False, VI("360 deg"))
        if op != "new":
            inp.participantBodies = [P.body]
        f = P.c.features.revolveFeatures.add(inp)
        f.name = name
        sk.sk.isVisible = False
        return f.bodies.item(0)

    P.body = cone("Cone", "0 mm", "0 mm", "pot_h")
    P.body.name = "maceta_redonda"

    # cactus flutes all round, following the cone, with round ends; cut first so the details stay solid
    tm = adsk.fusion.TemporaryBRepManager.get()
    U = adsk.fusion.BooleanTypes.UnionBooleanType
    bf = P.c.features.baseFeatures.add()
    bf.startEdit()
    for i in range(FLUTES):
        t = 2 * math.pi * (i + 0.5) / FLUTES
        r0, r1 = 1.75, 2.05
        q0, q1 = radius(FLUTE_Z0) + r0 - FLUTE_DEEP, radius(FLUTE_Z1) + r1 - FLUTE_DEEP
        a = P3(q0 * math.cos(t) / 10, q0 * math.sin(t) / 10, FLUTE_Z0 / 10)
        b = P3(q1 * math.cos(t) / 10, q1 * math.sin(t) / 10, FLUTE_Z1 / 10)
        c = tm.createCylinderOrCone(a, r0 / 10, b, r1 / 10)
        tm.booleanOperation(c, tm.createSphere(a, r0 / 10), U)
        tm.booleanOperation(c, tm.createSphere(b, r1 / 10), U)
        P.c.bRepBodies.add(c, bf)
    bf.finishEdit()
    bf.name = "Flute tools"
    P.combine(P.body, [b for b in P.c.bRepBodies if b != P.body], "cut", name="Cactus flutes")

    def detail(name, draw, h, turn, soft=0.0, pick=None, depth=34.0):
        """Draw flat in front, give it an even relief of h mm, bevel it, turn it to `turn` degrees."""
        sk = P.sketch("XZ", name + " sketch")
        prof = draw(sk)
        sk.finish()
        if not isinstance(prof, adsk.core.ObjectCollection):
            prof = adsk.core.ObjectCollection.create()
            for i in range(sk.sk.profiles.count):
                q = sk.sk.profiles.item(i)
                if pick is None or pick(q):
                    prof.add(q)
        f = P.extrude(sk, "%g mm" % depth, 1, "new", start="-60 mm", name=name, profiles=prof)
        bodies = list(f.bodies)
        skin = cone(name + " skin", "%g mm" % (h * 1.0096), "0 mm", "pot_h")
        coll = adsk.core.ObjectCollection.create()
        for i, b in enumerate(bodies):
            t = adsk.core.ObjectCollection.create()
            t.add(skin)
            inp = P.c.features.combineFeatures.createInput(b, t)
            inp.operation = lib.OPS["intersect"]
            inp.isKeepToolBodies = i < len(bodies) - 1
            P.c.features.combineFeatures.add(inp).name = name + " relief"
            if soft:
                edges = adsk.core.ObjectCollection.create()
                for fc in b.faces:
                    if isinstance(fc.geometry, adsk.core.Cone):
                        for lp in fc.loops:
                            if lp.isOuter:
                                for e in lp.edges:
                                    edges.add(e)
                for k in (1.0, 0.75, 0.5):
                    try:
                        P.chamfer(edges, "%g mm" % (soft * k), name=name + " bevel")
                        W.bevels[name] = soft * k
                        break
                    except RuntimeError:
                        W.bevels[name] = 0
            for fc in b.faces:
                fc.appearance = v1.appearance(W, PAINT[name]) if name in PAINT else petg(W)
            coll.add(b)
        if turn:
            inp = P.c.features.moveFeatures.createInput2(coll)
            m = adsk.core.Matrix3D.create()
            m.setToRotation(math.radians(turn), adsk.core.Vector3D.create(0, 0, 1), P3(0, 0, 0))
            inp.defineAsFreeMove(m)
            P.c.features.moveFeatures.add(inp).name = name + " place"
        for b in bodies:            # one at a time: a joint call once left the accent of "Jose" loose
            P.combine(P.body, [b], "join", name="Join " + name.lower())
        if P.c.bRepBodies.count != 1:
            raise RuntimeError("%s: %d loose bodies" % (name, P.c.bRepBodies.count - 1))

    two = lambda q: q.profileLoops.count == 2
    # her
    L = -FACE
    dx, dz = -10.5, 70.5

    def daisy(k):
        for i in range(8):
            t = math.radians(22.5 + 45 * i)
            c, s = math.cos(t), math.sin(t)
            k.sk.sketchCurves.sketchEllipses.add(pt(k, dx + 6.5 * c, dz + 6.5 * s), pt(k, dx + 10.2 * c, dz + 10.2 * s),
                                                 pt(k, dx + 6.5 * c - 2.1 * s, dz + 6.5 * s + 2.1 * c))
    detail("Daisy petals", daisy, 2.6, L, 1.1)
    detail("Daisy centre", lambda k: disc(k, dx, dz, 3.2), 3.6, L, 1.1)

    def eyes(z):
        def draw(k):
            for s in (-1, 1):
                disc(k, s * 9.6, z, 3.5, 4.6)
                disc(k, s * 9.6 + 1.0, z + 1.7, 1.3)
        return draw
    detail("Her eyes", eyes(49.0), 2.6, L, 1.2, two)

    for i in (0, 1):            # one lash of each eye at a time, so the strokes never cross in a sketch
        def one(k, i=i):
            a = (22, 58)[i]
            t = math.radians(a)
            for s in (-1, 1):
                x, z = s * (9.6 + 2.6 * math.cos(t)), 49.0 + 3.6 * math.sin(t)
                stroke(k, (x, z), (x + s * 4.0 * math.cos(t), z + 4.0 * math.sin(t)), 1.5)
        detail("Lashes %d" % (i + 1), one, 2.0, L)
    detail("Cheeks", lambda k: [disc(k, s * 13.6, 40.0, 3.0, 2.1) for s in (-1, 1)], 1.8, L, 0.7)
    detail("Smile", lambda k: arc_stroke(k, (0, 43.4), 5.4, 205, 335, 2.2), 2.2, L, 0.6)
    # him
    R = FACE
    detail("Hat crown", lambda k: loop(k, [("L", (-10.6, 65.0), (10.6, 65.0)), ("L", (10.6, 65.0), (9.4, 76.0)),
                                           ("A", (9.4, 76.0), (8.0, 79.4), (4.6, 80.6)), ("A", (4.6, 80.6), (0, 79.2), (-4.6, 80.6)),
                                           ("A", (-4.6, 80.6), (-8.0, 79.4), (-9.4, 76.0)), ("L", (-9.4, 76.0), (-10.6, 65.0))]), 2.4, R, 0.8)
    detail("Hat brim", lambda k: stroke(k, (-14.6, 64.6), (14.6, 64.6), 4.8), 3.6, R, 2.2)
    detail("Eyebrows", lambda k: [arc_stroke(k, (s * 9.6, 47.6), 9.4, 60, 120, 2.6) for s in (-1, 1)], 2.4, R, 1.0)
    detail("His eyes", eyes(49.0), 2.6, R, 1.2, two)
    detail("Nose", lambda k: disc(k, 0, 43.2, 3.0, 2.4), 3.4, R, 1.4)

    def moustache(k):
        half = [(0, 0.4), (4.4, 1.7), (9.0, -0.6), (12.0, -1.0), (13.6, 0.9), (15.4, 1.8), (16.7, -0.1), (15.0, -4.2), (10.4, -6.6),
                (4.9, -5.6), (0, -3.1)]
        c = adsk.core.ObjectCollection.create()
        for x, z in half + [(-x, z) for x, z in reversed(half[1:-1])]:
            c.add(pt(k, x, z + 38.0))
        k.sk.sketchCurves.sketchFittedSplines.add(c).isClosed = True
    detail("Moustache", moustache, 2.8, R, 1.2)
    detail("Heart", lambda k: heart(k, -0.6, 61.5, 7.8), 2.8, 0.001, 1.3)

    # their names, unrolled onto the cone: x = R sin(s / R) keeps every letter at its true width
    zc, rel = 12.6, 1.8
    rr = radius(zc) + rel

    def outline(s, text, h):
        inp = s.sketchTexts.createInput3("'%s'" % text, VI("%.5f mm" % h))
        inp.fontName = FONT
        inp.setAsMultiLine(P3(0, 0, 0), P3(60, 5, 0), adsk.core.HorizontalAlignments.LeftHorizontalAlignment,
                           adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
        t = s.sketchTexts.add(inp)
        cu = [c.copy() for c in t.asCurves()]
        t.deleteMe()
        q = [p for c in cu for p in _strokes(c)]
        return cu, [f(p[i] for p in q) * 10 for i in (0, 1) for f in (min, max)]
    probe = P.c.sketches.add(P.c.xYConstructionPlane)
    words = ("Margarita", "y", "Don Jos\u00e9")
    w10 = [outline(probe, w, 10.0)[1] for w in words]
    cap = 10.0 * 41.2 / (w10[0][1] - w10[0][0])
    boxes = [outline(probe, w, cap)[1] for w in words]
    probe.deleteMe()
    mid_y = (boxes[0][2] + boxes[0][3]) / 2
    widths, gap = [b[1] - b[0] for b in boxes], 3.8
    at = -(sum(widths) + 2 * gap) / 2
    for word, bx, wd in zip(words, boxes, widths):
        def draw(k, word=word, bx=bx):
            s = k.sk
            cu, _ = outline(s, word, cap)
            mx = (bx[0] + bx[1]) / 2

            def put(p):
                return pt(k, rr * math.sin((p.x * 10 - mx) / rr), zc + p.y * 10 - mid_y)
            out = []
            s.isComputeDeferred = True
            for c in cu:
                if isinstance(c, adsk.core.Line3D):
                    a, b = put(c.startPoint), put(c.endPoint)
                    s.sketchCurves.sketchLines.addByTwoPoints(a, b)
                    out.append([(a.x, a.y), (b.x, b.y)])
                else:
                    _, ctrl, deg, knots, rational, weights, periodic = c.getData()
                    ctrl = [put(p) for p in ctrl]
                    n = (adsk.core.NurbsCurve3D.createRational(ctrl, deg, knots, weights, periodic) if rational
                         else adsk.core.NurbsCurve3D.createNonRational(ctrl, deg, knots, periodic))
                    s.sketchCurves.sketchFittedSplines.addByNurbsCurve(n)
                    out.append(_strokes(n))
            s.isComputeDeferred = False
            filled = [q for q in s.profiles if _winding(out, *_inside(q)) != 0]
            if word == words[2]:        # the font's accent has tiny curves Fusion cannot join to a cone: drawn below
                acute = min(filled, key=lambda q: q.areaProperties().area)
                filled.remove(acute)
                bb = acute.boundingBox
                c = ((bb.minPoint.x + bb.maxPoint.x) / 2, (bb.minPoint.y + bb.maxPoint.y) / 2)
                W.acute = (c[k.ma[0]] * k.ma[1] * 10, c[k.mb[0]] * k.mb[1] * 10)
            coll = adsk.core.ObjectCollection.create()
            for q in filled:
                coll.add(q)
            W.shapes = getattr(W, "shapes", 0) + coll.count
            return coll
        turn = math.degrees((at + wd / 2) / rr)
        detail("Name " + word.replace("\u00e9", "e"), draw, rel, turn, depth=29.3)
        if word == words[2]:
            ax, az = W.acute
            detail("Accent", lambda k: stroke(k, (ax - 0.6, az - 0.1), (ax + 0.6, az + 0.75), 1.35), rel, turn, depth=29.3)
        at += wd + gap
    W.text = (cap, sum(widths) + 2 * gap)

    # inside, drain, soft edges
    room = cone("Room", "-wall * 1.0096", "floor_thk", "pot_h + 2 mm")
    P.fillet(P.edges(lambda e: near(bbox_mm(e)[2], mm("floor_thk")) and near(bbox_mm(e)[5], mm("floor_thk")), body=room), "4 mm", name="Round floor")
    P.combine(P.body, [room], "cut", name="Hollow")
    sk = P.sketch("XY", "Drain sketch")
    for x, y in ((0, 0), (14, 12), (-14, 12), (14, -12), (-14, -12)):
        sk.circle("%d mm" % x, "%d mm" % y, "drain_d")
    P.extrude(sk, "floor_thk", 1, "cut", start="0 mm", name="Drain")
    P.fillet(P.edges(lambda e: near(bbox_mm(e)[2], H) and near(bbox_mm(e)[5], H)), "1.4 mm", name="Soft rim")
    P.chamfer(P.edges(lambda e: near(bbox_mm(e)[2], 0) and near(bbox_mm(e)[5], 0) and bbox_mm(e)[3] - bbox_mm(e)[0] > 60), "0.8 mm", name="Bed edge")


def saucer(P, W):
    """A flower with 24 petals, as wide as the mouth of the pot."""
    n, rc, r = 24, 42.0, 8.0
    cs = [(rc * math.cos(2 * math.pi * i / n), rc * math.sin(2 * math.pi * i / n)) for i in range(n)]
    sk = P.sketch("XY", "Petals sketch")
    petals(sk, cs, r)
    P.extrude(sk, "saucer_h", 1, "new", start="0 mm", name="Petals")
    P.body.name = "platico_redondo"
    P.chamfer(P.edges(lambda e: near(bbox_mm(e)[2], 0) and near(bbox_mm(e)[5], 0)), "0.8 mm", name="Bed edge")
    sk = P.sketch("XY", "Inside petals sketch")
    petals(sk, cs, r - P.mm("saucer_wall"))
    P.extrude(sk, "saucer_h", 1, "cut", start="saucer_wall", name="Hollow petals")
    for y in (-20.0, 20.0):
        P.box("XY", "-28 mm", "28 mm", "%g mm" % (y - 1.2), "%g mm" % (y + 1.2), "rib_h", 1, "join", start="saucer_wall", name="Rib")


def petg(W):
    """Glossy black, a little lighter than the real filament so that the shapes show on screen."""
    try:
        a = W.d.appearances.itemByName("PETG negro")
    except RuntimeError:
        a = None
    if a:
        return a
    base = None
    for lb in adsk.core.Application.get().materialLibraries:
        for nm in ("Plastic - Glossy (Black)", "Plastic - Matte (White)"):
            try:
                base = base or lb.appearances.itemByName(nm)
            except RuntimeError:
                pass
    a = W.d.appearances.addByCopy(base, "PETG negro")
    set_colour(a, (58, 59, 64))
    return a


def set_colour(a, rgb):
    for p in a.appearanceProperties:
        if isinstance(p, adsk.core.ColorProperty) and p.id in ("opaque_albedo", "generic_diffuse"):
            p.value = adsk.core.Color.create(rgb[0], rgb[1], rgb[2], 255)


def painted(W, on):
    """Show the suggested touches of paint, or the bare black print."""
    for n in set(PAINT.values()):
        set_colour(v1.appearance(W, n), v1.COLOURS[n] if on else (58, 59, 64))
        adsk.doEvents()
    adsk.core.Application.get().activeViewport.refresh()
    adsk.doEvents()


def build():
    app = adsk.core.Application.get()
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    W = v1.Kit()
    W.d = adsk.fusion.Design.cast(app.activeProduct)
    W.d.designType = adsk.fusion.DesignTypes.ParametricDesignType
    W.root = W.d.rootComponent
    lib.set_params(W.d, PARAMS)
    W.d.computeAll()
    W.comp = {}
    petg(W)
    v1.add(W, "maceta_redonda", pot, 4.2)
    v1.add(W, "platico_redondo", saucer)
    for q in W.comp.values():
        for b in q.c.bRepBodies:
            b.appearance = petg(W)
    return W


def checks(W):
    P = W.comp["maceta_redonda"]
    b, s = P.c.bRepBodies.item(0), W.comp["platico_redondo"].c.bRepBodies.item(0)
    log = ["unhealthy features: %s" % ([(t.name, t.errorOrWarningMessage) for t in W.d.timeline if t.healthState != 0] or "none")]
    for n, x in (("maceta", b), ("platico", s)):
        bb = bbox_mm(x)
        log.append("%s: %d body, %.1f x %.1f x %.1f mm, %.1f cm3" % (n, x.parentComponent.bRepBodies.count, bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2], x.volume))
    log.append("mouth radius %.2f, base perimeter %.2f, height %.2f mm" % (P.mm("mouth_r"), 2 * math.pi * P.mm("base_r"), P.mm("pot_h")))
    tm = adsk.fusion.TemporaryBRepManager.get()
    a, t = tm.copy(b), tm.copy(s)
    m = adsk.core.Matrix3D.create()
    m.translation = adsk.core.Vector3D.create(0, 0, 0.42)
    tm.transform(a, m)
    x = tm.copy(a)
    tm.booleanOperation(x, t, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    m.translation = adsk.core.Vector3D.create(0, 0, 0.3)
    tm.transform(a, m)
    log.append("pot and saucer overlap %.3f mm3, gap to the petals %.2f mm" % (
        x.volume * 1000 if x.faces.count else 0.0, adsk.core.Application.get().measureManager.measureMinimumDistance(a, t).value * 10))
    log.append("letters: capitals %.1f mm, line %.0f mm, %d shapes; bevels %s" % (W.text[0], W.text[1], W.shapes, W.bevels))
    return "\n".join(log)


def export(W):
    for d in ("stl", "step", "model"):
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
    em = W.d.exportManager
    for n, q in W.comp.items():
        o = em.createSTLExportOptions(q.c.bRepBodies.item(0), os.path.join(OUT, "stl", n + ".stl"))
        o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        o.isBinaryFormat = True
        em.execute(o)
        em.execute(em.createSTEPExportOptions(os.path.join(OUT, "step", n + ".step"), q.c))
    em.execute(em.createFusionArchiveExportOptions(os.path.join(OUT, "model", "margarita-y-don-jose-redonda.f3d")))


def view(name, eye, size=(1500, 1300), room=1.15):
    v1.view(None, eye, room=room)
    vp = adsk.core.Application.get().activeViewport
    vp.visualStyle = adsk.core.VisualStyles.ShadedVisualStyle
    os.makedirs(os.path.join(OUT, "renders"), exist_ok=True)
    o = adsk.core.SaveImageFileOptions.create(os.path.join(OUT, "renders", name + ".png"))
    o.width, o.height, o.isAntiAliased, o.isBackgroundTransparent = size[0], size[1], True, True
    vp.saveAsImageFileWithOptions(o)
    vp.visualStyle = adsk.core.VisualStyles.ShadedWithVisibleEdgesOnlyVisualStyle
