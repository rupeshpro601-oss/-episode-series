#!/usr/bin/env python3
"""STICKORA character system.

One figure, built from traits, drawn in "head radii" and scaled by the pen, so
every number below is in the same unit space (head radius R = 1).

    from characters import CHARACTERS, render
    img = render(CHARACTERS["jensen"], height=900, pose="talk", expr="smirk")

Look: flat cut-out cartoons, soft line art, two-tone palette, one directional
light pass.  Poses: stand, talk, point.  Props: chip, cup, paper, folder.
Expr: neutral, smile, smirk, talk, worry, shock, angry, sad.
"""
import math
import os

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "brand", "fonts")

SKIN_SHADE = (150, 92, 62)
INK_SOFT = (38, 32, 28)

# geometry, in head radii
HEAD_CY = 2.0
SHOULDER_Y = 3.46
HIP_Y = 5.92
FOOT_Y = 9.44
UNIT_H = 10.35


def d_font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def shade(col, k):
    return tuple(max(0, min(255, int(c * k))) for c in col)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ------------------------------------------------------------------ geometry
def chaikin(pts, it=2):
    for _ in range(it):
        out, n = [], len(pts)
        for i in range(n):
            p, q = pts[i], pts[(i + 1) % n]
            out.append((p[0] * 0.75 + q[0] * 0.25, p[1] * 0.75 + q[1] * 0.25))
            out.append((p[0] * 0.25 + q[0] * 0.75, p[1] * 0.25 + q[1] * 0.75))
        pts = out
    return pts


def ellipse_pts(cx, cy, rx, ry, steps=64):
    return [(cx + rx * math.cos(2 * math.pi * i / steps),
             cy + ry * math.sin(2 * math.pi * i / steps)) for i in range(steps)]


class Pen:
    """Draws in unit space: 1 unit = head radius, origin x=0 at the body centre."""

    def __init__(self, draw, k, cx):
        self.dr, self.k, self.cx = draw, k, cx

    def _p(self, p):
        return (self.cx + p[0] * self.k, p[1] * self.k)

    def _pts(self, pts):
        return [self._p(p) for p in pts]

    def _box(self, b):
        x0, y0, x1, y1 = b
        x0, x1 = sorted((self.cx + x0 * self.k, self.cx + x1 * self.k))
        y0, y1 = sorted((y0 * self.k, y1 * self.k))
        return [x0, y0, x1, y1]

    def line(self, xy, fill=None, width=0.05, joint=None):
        self.dr.line(self._pts(xy), fill=fill, width=max(1, int(width * self.k)),
                     joint=joint)

    def polygon(self, xy, fill=None, outline=None, width=0.05):
        self.dr.polygon(self._pts(xy), fill=fill, outline=outline,
                        width=max(1, int(width * self.k)))

    def ellipse(self, box, fill=None, outline=None, width=0.05):
        self.dr.ellipse(self._box(box), fill=fill, outline=outline,
                        width=max(1, int(width * self.k)))

    def arc(self, box, start, end, fill=None, width=0.05):
        self.dr.arc(self._box(box), start, end, fill=fill, width=max(1, int(width * self.k)))

    def rectangle(self, box, fill=None, outline=None, width=0.05):
        self.dr.rectangle(self._box(box), fill=fill, outline=outline,
                          width=max(1, int(width * self.k)))

    def rounded_rectangle(self, box, radius=0.05, fill=None, outline=None, width=0.05):
        self.dr.rounded_rectangle(self._box(box), radius=radius * self.k, fill=fill,
                                  outline=outline, width=max(1, int(width * self.k)))


def shape(p, pts, fill, line=None, ow=0.05):
    if line and ow:
        p.line(list(pts) + [pts[0]], fill=line, width=ow * 2, joint="curve")
    p.polygon(pts, fill=fill)


def capsule(p, p0, p1, r0, r1, fill, line, ow):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy) or 1.0
    ux, uy = dx / ln, dy / ln
    nx, ny = -uy, ux
    pts = []
    for i in range(13):
        t = i / 12
        r = r0 + (r1 - r0) * t
        pts.append((p0[0] + dx * t + nx * r, p0[1] + dy * t + ny * r))
    for i in range(13):
        a = math.pi * i / 12
        pts.append((p1[0] + (nx * math.cos(a) + ux * math.sin(a)) * r1,
                    p1[1] + (ny * math.cos(a) + uy * math.sin(a)) * r1))
    for i in range(13):
        t = 1 - i / 12
        r = r0 + (r1 - r0) * t
        pts.append((p0[0] + dx * t - nx * r, p0[1] + dy * t - ny * r))
    for i in range(13):
        a = math.pi * i / 12
        pts.append((p0[0] + (-nx * math.cos(a) - ux * math.sin(a)) * r0,
                    p0[1] + (-ny * math.cos(a) - uy * math.sin(a)) * r0))
    shape(p, pts, fill, line, ow)


def blob(p, cx, cy, rx, ry, fill, line, ow):
    shape(p, ellipse_pts(cx, cy, rx, ry), fill, line, ow)


# ------------------------------------------------------------------- face
def draw_eye(p, cx, cy, spec, expr, ow):
    ink = spec["ink"]
    wide = 1.16 if expr in ("shock", "worry") else 1.0
    rx, ry = 0.170 * wide, 0.148
    if expr in ("smile", "angry"):
        ry *= 0.84
    p.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(252, 249, 243))
    ix = cx + 0.010
    p.ellipse([ix - 0.090, cy - 0.090, ix + 0.090, cy + 0.090],
              fill=spec.get("iris", (86, 62, 42)))
    p.ellipse([ix - 0.046, cy - 0.046, ix + 0.046, cy + 0.046], fill=(24, 20, 18))
    p.ellipse([ix - 0.038, cy - 0.066, ix + 0.004, cy - 0.030], fill=(255, 255, 255))
    lid = 1.9 if spec.get("male") else 1.6
    p.arc([cx - rx, cy - ry - 0.012, cx + rx, cy + ry * 1.55], 196, 344, fill=ink,
          width=ow * lid)
    p.arc([cx - rx * 0.88, cy - ry * 0.15, cx + rx * 0.88, cy + ry * 1.02], 22, 158,
          fill=mix(ink, (255, 255, 255), 0.55), width=ow * 0.9)
    if expr == "worry":
        p.arc([cx - rx, cy - ry * 2.5, cx + rx, cy - ry * 0.35], 200, 340, fill=ink,
              width=ow * 1.1)


def draw_brow(p, cx, cy, spec, expr, ow, side=1):
    ink = spec["brow"]
    w = 0.19
    if expr == "angry":
        pts = [(cx - w * side, cy - 0.055), (cx + w * side, cy + 0.028)]
        th = 0.060
    elif expr == "worry":
        pts = [(cx - w, cy + 0.028), (cx + w, cy - 0.030)]
        th = 0.050
    elif expr == "shock":
        pts = [(cx - w, cy - 0.070), (cx + w, cy - 0.070)]
        th = 0.046
    elif expr == "smirk" and side < 0:
        pts = [(cx - w, cy + 0.008), (cx + w, cy - 0.042)]
        th = 0.048
    else:
        pts = [(cx - w, cy + 0.010), (cx + w, cy - 0.018)]
        th = 0.050 if spec.get("male") else 0.038
    p.line(pts, fill=ink, width=th * 1.9, joint="curve")
    for q in pts:
        p.ellipse([q[0] - th, q[1] - th, q[0] + th, q[1] + th], fill=ink)


def draw_mouth(p, cy, spec, expr, ow):
    ink = spec["ink"]
    lip = spec.get("lip", (172, 98, 84))
    if expr == "talk":
        shape(p, ellipse_pts(0, cy + 0.02, 0.130, 0.100), (92, 44, 44), ink, ow * 0.9)
        p.ellipse([-0.072, cy + 0.045, 0.072, cy + 0.100], fill=(196, 106, 106))
    elif expr == "smile":
        p.arc([-0.185, cy - 0.125, 0.185, cy + 0.105], 18, 162, fill=ink, width=ow * 1.3)
    elif expr == "shock":
        shape(p, ellipse_pts(0, cy + 0.02, 0.082, 0.092), (86, 44, 46), ink, ow * 0.9)
    elif expr in ("worry", "sad"):
        p.arc([-0.165, cy + 0.015, 0.165, cy + 0.195], 200, 340, fill=ink, width=ow * 1.2)
    elif expr == "angry":
        p.line([(-0.165, cy + 0.060), (0.165, cy + 0.030)], fill=ink, width=ow * 1.3)
    elif expr == "smirk":
        p.arc([-0.165, cy - 0.095, 0.195, cy + 0.115], 8, 118, fill=ink, width=ow * 1.25)
    else:
        p.line([(-0.140, cy + 0.026), (0.0, cy + 0.042), (0.140, cy + 0.018)],
               fill=lip if not spec.get("male") else ink, width=ow * 1.1, joint="curve")


def draw_glasses(p, spec, ow):
    ink = spec.get("frame", (34, 30, 28))
    fw = ow * 1.7
    rx, ry = 0.222, 0.192
    cy = 1.98
    for sx in (-1, 1):
        cx = sx * 0.40
        if spec.get("glasses") == "rect":
            p.rounded_rectangle([cx - rx, cy - 0.02 - ry, cx + rx, cy - 0.02 + ry * 0.90],
                                radius=0.075, outline=ink, width=fw)
        else:
            p.ellipse([cx - rx, cy - 0.02 - ry, cx + rx, cy - 0.02 + ry], outline=ink, width=fw)
    p.line([(-0.158, cy - 0.030), (0.158, cy - 0.030)], fill=ink, width=fw)
    for sx in (-1, 1):
        p.line([(sx * 0.642, cy - 0.055), (sx * 1.010, cy - 0.030)], fill=ink, width=fw)
    for sx in (-1, 1):
        p.arc([sx * 0.40 - 0.16, cy - 0.20, sx * 0.40 + 0.02, cy + 0.06], 205, 300,
              fill=(255, 255, 255), width=ow * 0.9)


def draw_hair_back(p, spec, ow):
    hair, line, style = spec["hair"], spec["hair_line"], spec["style"]
    if style in ("bob", "long"):
        drop = 3.02 if style == "bob" else 4.10
        pts = [(-1.05, 1.05), (-1.14, 1.90), (-1.05, drop), (-0.70, drop + 0.07),
               (0.70, drop + 0.07), (1.05, drop), (1.14, 1.90), (1.05, 1.05)]
        shape(p, chaikin(pts), hair, line, ow)
    elif style == "ponytail":
        pts = [(-0.88, 1.55), (-1.30, 2.10), (-1.42, 3.00), (-1.12, 2.62), (-0.90, 1.95)]
        shape(p, chaikin(pts), hair, line, ow)


def skull_pt(a, scale=1.0):
    c, sn = math.cos(a), math.sin(a)
    ex = math.copysign(abs(c) ** (2 / 2.55), c) * scale
    ey = math.copysign(abs(sn) ** (2 / 2.55), sn) * 1.06 * scale
    if ey > 0:
        ex *= 0.94
    return (ex, HEAD_CY + ey)


def draw_hair_front(p, spec, ow):
    """A cap that follows the skull, closed along a hairline."""
    hair, line, style = spec["hair"], spec["hair_line"], spec["style"]
    scale = 1.10

    if style == "bald":
        for sx in (-1, 1):
            pts = [(sx * 0.88, 1.62), (sx * 1.05, 1.72), (sx * 1.02, 2.06), (sx * 0.90, 1.98)]
            shape(p, chaikin(pts), hair, line, ow * 0.8)
        return

    if style == "receding":
        hairline = [(1.04, 1.52), (0.80, 1.44), (0.48, 1.56), (0.18, 1.44),
                    (-0.18, 1.44), (-0.48, 1.56), (-0.80, 1.44), (-1.04, 1.52)]
        scale = 1.06
    elif style == "swept":
        hairline = [(1.04, 1.48), (0.78, 1.28), (0.44, 1.10), (0.02, 1.08),
                    (-0.40, 1.14), (-0.78, 1.30), (-1.04, 1.48)]
    elif style in ("bob", "long", "ponytail"):
        hairline = [(1.04, 1.52), (0.64, 1.26), (0.18, 1.16), (-0.24, 1.18),
                    (-0.70, 1.30), (-1.04, 1.54)]
    else:
        hairline = [(1.04, 1.50), (0.68, 1.22), (0.20, 1.12), (-0.32, 1.16),
                    (-0.76, 1.30), (-1.04, 1.50)]

    cap = [skull_pt(math.pi + math.pi * i / 40, scale) for i in range(41)]
    shape(p, chaikin(cap + hairline, 1), hair, line, ow)

    if style in ("bob", "long", "ponytail"):
        # side curtains down past the jaw
        for sx in (-1, 1):
            pts = [(sx * 0.92, 1.55), (sx * 1.13, 1.80), (sx * 1.10, 2.55),
                   (sx * 0.96, 2.70), (sx * 0.86, 2.30), (sx * 0.90, 1.90)]
            shape(p, chaikin(pts, 2), hair, line, ow * 0.9)
    elif style == "swept":
        # a thin darker layer right under the fringe line, for depth
        pts = [(0.62, 1.10), (0.96, 1.24), (1.00, 1.44), (0.52, 1.28), (0.14, 1.16)]
        shape(p, chaikin(pts, 2), shade(hair, 0.90), None, 0)
        for sx in (-1, 1):
            shape(p, [(sx * 0.88, 1.46), (sx * 0.99, 1.44), (sx * 0.96, 1.92),
                      (sx * 0.88, 1.86)], hair, line, ow * 0.5)

    # a few strands instead of a shiny highlight
    for k, (x0, x1, yy) in enumerate(((-0.55, -0.10, 1.05), (-0.30, 0.16, 0.98),
                                      (0.10, 0.52, 1.06))):
        p.line([(x0, yy + 0.06), (x0 + (x1 - x0) * 0.5, yy), (x1, yy + 0.07)],
               fill=mix(hair, (255, 255, 255), 0.22), width=ow * 0.8, joint="curve")


def draw_beard(p, spec, ow):
    kind = spec.get("beard")
    if not kind:
        return
    hair, line = spec["hair"], spec["hair_line"]
    if kind == "full":
        pts = [(-0.92, 2.10), (-0.98, 2.60), (-0.72, 3.00), (-0.30, 3.13), (0.0, 3.08),
               (0.30, 3.13), (0.72, 3.00), (0.98, 2.60), (0.92, 2.10), (0.62, 2.50),
               (0.20, 2.68), (-0.20, 2.68), (-0.62, 2.50)]
        shape(p, chaikin(pts), hair, line, ow)
    elif kind == "goatee":
        pts = [(-0.26, 2.58), (-0.30, 2.92), (0.0, 3.04), (0.30, 2.92), (0.26, 2.58)]
        shape(p, chaikin(pts), hair, line, ow)


def draw_head(p, spec, expr, ow):
    skin, line = spec["skin"], spec["skin_line"]
    for sx in (-1, 1):
        blob(p, sx * 0.99, 2.02, 0.135, 0.180, skin, line, ow)
        p.arc([sx * 0.94 - 0.06, 1.94, sx * 0.94 + 0.06, 2.14],
              0 if sx > 0 else 180, 180 if sx > 0 else 360,
              fill=mix(skin, SKIN_SHADE, 0.55), width=ow * 0.8)

    pts = []
    for i in range(84):
        a = 2 * math.pi * i / 84
        c, sn = math.cos(a), math.sin(a)
        ex = math.copysign(abs(c) ** (2 / 2.55), c)
        ey = math.copysign(abs(sn) ** (2 / 2.55), sn) * 1.06
        if ey > 0:
            ex *= 0.94
        pts.append((ex, HEAD_CY + ey))
    shape(p, pts, skin, line, ow)

    # jaw shading, kept soft
    p.arc([-0.92, 1.86, 0.92, 3.02], 32, 148, fill=mix(skin, SKIN_SHADE, 0.20), width=ow * 1.2)

    if spec.get("age", 0) >= 0.55:
        for yy in (1.22, 1.34):
            p.arc([-0.52, yy - 0.09, 0.52, yy + 0.09], 202, 338,
                  fill=mix(line, skin, 0.50), width=ow * 0.9)

    nose = mix(line, skin, 0.15)
    p.line([(-0.02, 2.10), (-0.09, 2.32), (0.06, 2.38)], fill=nose, width=ow * 1.2,
           joint="curve")

    for sx in (-1, 1):
        draw_eye(p, sx * 0.40, 1.94, spec, expr, ow)
        draw_brow(p, sx * 0.40, 1.58, spec, expr, ow, side=sx)
    draw_mouth(p, 2.62, spec, expr, ow)

    if spec.get("age", 0) >= 0.5:
        for sx in (-1, 1):
            p.arc([sx * 0.40 - 0.21, 2.00, sx * 0.40 + 0.21, 2.20], 12, 168,
                  fill=mix(line, skin, 0.62), width=ow * 0.8)

    if spec.get("glasses"):
        draw_glasses(p, spec, ow)
    draw_beard(p, spec, ow)


def hand(p, cx, cy, spec, kind, ow):
    skin, line = spec["skin"], spec["skin_line"]
    r = 0.265
    if kind == "point":
        blob(p, cx, cy, r * 0.82, r * 0.74, skin, line, ow)
        p.line([(cx, cy - 0.03), (cx + 0.30, cy - 0.09)], fill=skin, width=r * 0.55)
        p.line([(cx, cy - 0.03), (cx + 0.30, cy - 0.09)], fill=line, width=ow * 1.1)
    elif kind == "open":
        blob(p, cx, cy, r * 0.90, r * 0.80, skin, line, ow)
        for k in range(3):
            p.line([(cx + 0.02, cy - 0.10 + k * 0.11), (cx + 0.26, cy - 0.15 + k * 0.12)],
                   fill=line, width=ow * 0.8)
    else:
        blob(p, cx, cy, r * 0.82, r, skin, line, ow)
        # thumb
        blob(p, cx - r * 0.62, cy - r * 0.18, r * 0.30, r * 0.36, skin, line, ow * 0.9)
        for k in range(2):
            p.line([(cx - r * 0.10, cy + r * 0.10 + k * r * 0.26),
                    (cx + r * 0.46, cy + r * 0.04 + k * r * 0.26)],
                   fill=mix(line, skin, 0.35), width=ow * 0.7)


def draw_body(p, spec, pose, ow):
    skin, line = spec["skin"], spec["skin_line"]
    outer, cloth = spec["outer"], spec["cloth"]
    cloth_line = shade(cloth, 0.55)

    # neck
    shape(p, chaikin([(-0.30, 2.66), (-0.34, 3.24), (0.34, 3.24), (0.30, 2.66)]),
          skin, line, ow)
    p.ellipse([-0.34, 2.82, 0.34, 3.06], fill=mix(skin, SKIN_SHADE, 0.48))

    # legs + shoes
    for sx in (-1, 1):
        capsule(p, (sx * 0.32, HIP_Y + 0.02), (sx * 0.36, FOOT_Y - 0.34),
                0.330, 0.215, spec["trousers"], shade(spec["trousers"], 0.5), ow)
        shoes = [(sx * 0.40 - 0.28, FOOT_Y - 0.34), (sx * 0.40 + 0.27, FOOT_Y - 0.34),
                 (sx * 0.40 + 0.32, FOOT_Y - 0.06), (sx * 0.40 - 0.34, FOOT_Y - 0.06)]
        shape(p, chaikin(shoes), spec["shoes"], shade(spec["shoes"], 0.35), ow)

    # torso: sloped shoulders, tapered waist
    hem = 6.04
    pts = [(-0.92, 3.42), (-1.02, 4.10), (-0.94, 5.30), (-0.92, hem),
           (0.92, hem), (0.94, 5.30), (1.02, 4.10), (0.92, 3.42),
           (0.56, 3.28), (0.0, 3.34), (-0.56, 3.28)]
    shape(p, chaikin(pts), cloth, cloth_line, ow)

    if outer in ("blazer", "coat"):
        # shirt only shows in the V between the lapels
        shape(p, [(-0.22, 3.28), (0.22, 3.28), (0.10, 4.72), (-0.10, 4.72)],
              spec["shirt"], shade(spec["shirt"], 0.74), ow * 0.7)
        for sx in (-1, 1):
            # collar band
            shape(p, [(sx * 0.26, 3.30), (sx * 0.52, 3.40), (sx * 0.38, 3.78),
                      (sx * 0.20, 3.58)], shade(cloth, 1.30), cloth_line, ow * 0.6)
            lp = [(sx * 0.02, 3.34), (sx * 0.52, 3.44), (sx * 0.36, 4.30),
                  (sx * 0.10, 4.70), (sx * 0.06, 4.04)]
            shape(p, chaikin(lp), shade(cloth, 1.22), cloth_line, ow * 0.8)
        if spec.get("tie"):
            shape(p, [(-0.066, 3.56), (0.066, 3.56), (0.090, 3.94), (0.040, 4.44),
                      (0.0, 4.62), (-0.040, 4.44), (-0.090, 3.94)],
                  spec["tie"], shade(spec["tie"], 0.6), ow * 0.7)
        # closed front seam + buttons
        p.line([(0.0, 4.78), (0.0, hem - 0.06)], fill=cloth_line, width=ow * 0.9)
        for k in range(2):
            cy = 5.16 + k * 0.34
            p.ellipse([-0.038, cy - 0.038, 0.038, cy + 0.038], fill=shade(cloth, 0.62))
    elif outer == "jacket":
        shape(p, [(-0.36, 3.30), (0.36, 3.30), (0.30, 4.56), (0.0, 4.80), (-0.30, 4.56)],
              spec["shirt"], shade(spec["shirt"], 0.72), ow * 0.8)
        for sx in (-1, 1):
            lp = [(sx * 0.10, 3.28), (sx * 0.62, 3.38), (sx * 0.44, 4.38), (sx * 0.10, 4.02)]
            shape(p, chaikin(lp), shade(cloth, 1.10), cloth_line, ow * 0.8)
        p.line([(0.0, 4.50), (0.0, hem - 0.10)], fill=shade(cloth, 0.62), width=ow * 1.1)
        p.ellipse([-0.045, 4.44, 0.045, 4.56], fill=shade(cloth, 0.45))
    else:
        shape(p, [(-0.26, 3.34), (0.26, 3.34), (0.0, 3.84)], spec["shirt"],
              shade(spec["shirt"], 0.74), ow * 0.8)
        for k in range(3):
            p.ellipse([-0.032, 4.06 + k * 0.48, 0.032, 4.12 + k * 0.48],
                      fill=shade(cloth, 0.58))

    if outer in ("blazer", "coat") and spec.get("pocket"):
        shape(p, [(-0.50, 4.58), (-0.30, 4.54), (-0.34, 4.40), (-0.52, 4.44)],
              spec["pocket"], shade(spec["pocket"], 0.72), ow * 0.5)

    # folds
    for sx in (-1, 1):
        p.arc([sx * 0.55, 4.56, sx * 1.14, 6.16], 250, 350, fill=shade(cloth, 0.84),
              width=ow * 1.0)

    if pose == "talk":
        capsule(p, (0.92, 3.80), (1.24, 4.62), 0.215, 0.175, cloth, cloth_line, ow)
        capsule(p, (1.24, 4.62), (1.54, 3.96), 0.175, 0.152, cloth, cloth_line, ow)
        hand(p, 1.58, 3.76, spec, "open", ow)
        capsule(p, (-0.92, 3.80), (-1.10, 5.30), 0.215, 0.170, cloth, cloth_line, ow)
        capsule(p, (-1.10, 5.30), (-1.06, 6.30), 0.170, 0.150, cloth, cloth_line, ow)
        hand(p, -1.06, 6.46, spec, "rest", ow)
    elif pose == "point":
        capsule(p, (0.92, 3.80), (1.46, 4.18), 0.215, 0.175, cloth, cloth_line, ow)
        capsule(p, (1.46, 4.18), (2.24, 3.84), 0.175, 0.150, cloth, cloth_line, ow)
        hand(p, 2.38, 3.78, spec, "point", ow)
        capsule(p, (-0.92, 3.80), (-1.10, 5.30), 0.215, 0.170, cloth, cloth_line, ow)
        capsule(p, (-1.10, 5.30), (-1.06, 6.30), 0.170, 0.150, cloth, cloth_line, ow)
        hand(p, -1.06, 6.46, spec, "rest", ow)
    else:
        for sx in (-1, 1):
            capsule(p, (sx * 0.92, 3.80), (sx * 1.10, 5.30), 0.215, 0.170, cloth,
                    cloth_line, ow)
            capsule(p, (sx * 1.10, 5.30), (sx * 1.06, 6.30), 0.170, 0.150, cloth,
                    cloth_line, ow)
            hand(p, sx * 1.06, 6.46, spec, "rest", ow)


def draw_prop(p, spec, prop, pose, ow):
    if not prop:
        return
    hx, hy = (1.58, 3.76) if pose == "talk" else (1.06, 6.46)
    if prop == "chip":
        w, h = 0.60, 0.42
        p.rounded_rectangle([hx - w / 2, hy - h - 0.04, hx + w / 2, hy - 0.04],
                            radius=0.05, fill=(44, 60, 44), outline=(176, 204, 158),
                            width=ow)
        p.rectangle([hx - w * 0.20, hy - h * 0.70, hx + w * 0.20, hy - h * 0.32],
                    fill=(28, 38, 28))
    elif prop == "cup":
        p.rounded_rectangle([hx - 0.15, hy - 0.50, hx + 0.15, hy - 0.06], radius=0.05,
                            fill=(238, 234, 224), outline=INK_SOFT, width=ow)
        p.arc([hx + 0.09, hy - 0.40, hx + 0.29, hy - 0.18], 300, 120, fill=INK_SOFT,
              width=ow)
    elif prop == "paper":
        shape(p, [(hx - 0.24, hy - 0.12), (hx + 0.30, hy - 0.34), (hx + 0.36, hy + 0.14),
                  (hx - 0.18, hy + 0.36)], (246, 240, 225), INK_SOFT, ow * 0.9)
        for k in range(3):
            p.line([(hx - 0.14, hy + 0.02 + k * 0.08), (hx + 0.20, hy - 0.10 + k * 0.08)],
                   fill=(132, 122, 108), width=ow * 0.7)
    elif prop == "folder":
        p.rounded_rectangle([hx - 0.28, hy - 0.38, hx + 0.28, hy + 0.18], radius=0.03,
                            fill=(198, 158, 86), outline=(122, 92, 48), width=ow)


def _lighting(img):
    a = img.split()[3]
    w, h = img.size
    g = Image.new("L", (40, 56))
    px = g.load()
    for y in range(56):
        for x in range(40):
            px[x, y] = int(255 - 58 * (x / 39 * 0.5 + y / 55 * 0.5))
    g = g.resize((w, h), Image.BICUBIC)
    levels = g.point(lambda v: int((255 - v) * 0.55))
    layer = Image.new("RGBA", (w, h), (52, 34, 22, 255))
    layer.putalpha(ImageChops.multiply(levels, a))
    return Image.alpha_composite(img, layer)


def render(spec, height=900, pose="stand", expr="neutral", prop=None, pad=0.12):
    k = height / UNIT_H
    W = int(6.2 * k)
    H = int((UNIT_H + 0.2) * k)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pen = Pen(ImageDraw.Draw(img, "RGBA"), k, W / 2)
    ow = 0.052
    spec = dict(spec)
    spec.setdefault("ink", shade(spec["skin_line"], 0.55))

    draw_hair_back(pen, spec, ow)
    draw_body(pen, spec, pose, ow)
    draw_head(pen, spec, expr, ow)
    draw_hair_front(pen, spec, ow)
    draw_prop(pen, spec, prop, pose, ow)

    img = _lighting(img)
    box = img.getbbox()
    return img.crop(box) if box else img


# ---------------------------------------------------------------------- cast
CHARACTERS = {
    "jensen": dict(
        skin=(228, 178, 140), skin_line=(150, 96, 62), hair=(186, 184, 178),
        hair_line=(120, 118, 112), brow=(120, 118, 112), iris=(96, 74, 52),
        style="swept", glasses="round", age=0.85, male=True,
        outer="jacket", cloth=(40, 42, 48), shirt=(30, 32, 36), tie=None,
        trousers=(46, 48, 54), shoes=(30, 30, 34),
    ),
    "alice": dict(
        skin=(238, 200, 166), skin_line=(158, 108, 78), hair=(28, 26, 32),
        hair_line=(14, 12, 16), brow=(54, 42, 42), iris=(62, 44, 38),
        style="bob", glasses=None, age=0.18, male=False,
        outer="shirt", cloth=(152, 40, 50), shirt=(246, 236, 220), tie=None,
        trousers=(50, 48, 58), shoes=(32, 30, 36), lip=(176, 94, 84),
    ),
    "leeson": dict(
        skin=(232, 186, 152), skin_line=(150, 96, 64), hair=(78, 52, 38),
        hair_line=(44, 28, 20), brow=(62, 42, 30), iris=(72, 52, 36),
        style="swept", glasses=None, age=0.30, male=True,
        outer="blazer", cloth=(40, 62, 96), shirt=(240, 238, 230), tie=(152, 42, 46),
        trousers=(40, 52, 70), shoes=(38, 32, 30), pocket=(232, 228, 216),
    ),
    "chairman": dict(
        skin=(226, 192, 170), skin_line=(148, 104, 84), hair=(228, 224, 216),
        hair_line=(152, 148, 140), brow=(152, 148, 142), iris=(90, 88, 84),
        style="receding", glasses="rect", age=0.95, male=True,
        outer="blazer", cloth=(64, 62, 74), shirt=(246, 242, 232), tie=(94, 42, 46),
        trousers=(54, 52, 62), shoes=(30, 28, 30), pocket=(252, 248, 238),
    ),
    "auditor": dict(
        skin=(200, 150, 118), skin_line=(126, 86, 60), hair=(36, 32, 32),
        hair_line=(18, 16, 16), brow=(42, 34, 32), iris=(58, 44, 34),
        style="ponytail", glasses="rect", age=0.40, male=False,
        outer="blazer", cloth=(54, 68, 58), shirt=(240, 236, 224), tie=None,
        trousers=(46, 52, 50), shoes=(36, 32, 32), lip=(170, 98, 86),
    ),
    "trader": dict(
        skin=(214, 162, 124), skin_line=(136, 92, 62), hair=(32, 28, 26),
        hair_line=(16, 14, 14), brow=(40, 32, 28), iris=(56, 40, 30),
        style="short", glasses=None, age=0.22, male=True,
        outer="shirt", cloth=(212, 208, 196), shirt=(248, 244, 234), tie=(46, 86, 64),
        trousers=(62, 64, 72), shoes=(34, 32, 32),
    ),
}


if __name__ == "__main__":
    out = os.path.join(ROOT, "brand", "out")
    os.makedirs(out, exist_ok=True)
    for name, spec in CHARACTERS.items():
        render(spec, 820, pose="talk", expr="talk").save(os.path.join(out, f"{name}.png"))
    print("wrote", out)
