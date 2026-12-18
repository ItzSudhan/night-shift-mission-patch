"""Writes entry.png: a retro-futuristic screen-printed mission patch for an
autonomous night-shift AI operator: one wide-awake lens in a headset,
cradled by the moon, keeping watch over a sleeping city. Pure standard library."""

import math
import os
import sys

# the grader runs `python3 -P`, which leaves this folder off sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from draw import (Canvas, circle, ellipse, rrect, stroke, smooth_open, smooth_closed,
                  transform, linear, radial, stops, hexc, save, arc_pts, subtract,
                  arc_text_strokes, intersect)

W = H = 1024
CX, CY = 512, 512

NAVY = hexc('0E1A3E')
INK = hexc('070B1A')
CREAM = hexc('F6EAD0')
AMBER = hexc('FFB01F')
AMBER_D = hexc('C9780E')
ORANGE = hexc('EF5B2B')
ORANGE_D = hexc('B83A16')
TEAL = hexc('2FC2B0')
STEEL = hexc('9AA8B6')

EYE = (536, 474)


def star4(cx, cy, r, k=0.3, rot=0.0):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2 + rot
        rr = r if i % 2 == 0 else r * k
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def star5(cx, cy, r, k=0.45):
    pts = []
    for i in range(10):
        a = math.pi / 5 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * k
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def card(c):
    # a dark card, so the patch's bright edge jumps off it
    c.full(radial(512, 470, 760, hexc('1A2347'), hexc('080C1C')))
    c.fill(circle(CX + 8, CY + 16, 478), hexc('000000'), alpha=0.6, blur=22)


def border(c):
    # a merrowed signal-orange edge, then a cream lettering band
    c.fill(circle(CX, CY, 480), ORANGE)
    for i in range(260):
        a = 2 * math.pi * i / 260
        r0, r1 = 456, 476
        p0 = (CX + r0 * math.cos(a), CY + r0 * math.sin(a))
        p1 = (CX + r1 * math.cos(a + 0.012), CY + r1 * math.sin(a + 0.012))
        c.line([p0, p1], 3.4, ORANGE_D, alpha=0.6)
    c.fill(circle(CX, CY, 452), INK)
    c.fill(circle(CX, CY, 442), CREAM)
    c.fill(circle(CX, CY, 334), INK)


def lettering(c):
    top = arc_text_strokes('NIGHT SHIFT', CX, CY, 388, 64, spacing=1.9, top=True)
    bot = arc_text_strokes('AI OPERATOR', CX, CY, 388, 64, spacing=1.9, top=False)
    cs = []
    for pl in top + bot:
        cs += stroke(pl, 15)
    c.fill(cs, INK)
    for a in (180, 0):
        x = CX + 388 * math.cos(math.radians(a))
        y = CY + 388 * math.sin(math.radians(a))
        c.fill(star5(x, y + 2, 30), ORANGE)


def sky(c):
    dm = c.fill(circle(CX, CY, 324), stops((0, 188), (0, 836), [hexc('0A1130'), NAVY, hexc('1E3F6E')]))
    # screen-print halftone glow rising behind the rooftops
    for gy in range(560, 800, 15):
        for gx in range(190, 840, 15):
            x = gx + (7 if (gy // 15) % 2 else 0)
            t = (gy - 560) / 240
            r = 0.8 + 4.6 * t * t
            if (x - CX) ** 2 + (gy - CY) ** 2 < 318 ** 2:
                c.fill(circle(x, gy, r, 10), TEAL, alpha=0.45, clip=dm)
    for x, y, r in ((300, 300, 12), (740, 330, 16), (690, 250, 8), (780, 470, 9),
                    (262, 600, 7), (410, 236, 7), (800, 590, 6)):
        c.fill(star4(x, y, r), CREAM, clip=dm)
    return dm


def moon(c, dm):
    # a big amber crescent cradling the lens
    m = c.mask(circle(470, 474, 250))
    bite = c.mask(circle(574, 444, 214))
    cres = subtract(m, bite)
    c.paint_mask(intersect(cres, dm), AMBER)
    # a hard screen-print shadow along the crescent's back
    back = subtract(m, c.mask(circle(486, 462, 244)))
    c.paint_mask(intersect(intersect(back, cres), dm), AMBER_D)


def city(c, dm):
    rnd = 11
    x = 180
    while x < 850:
        rnd = (rnd * 1103515245 + 12345) & 0x7fffffff
        w = 40 + rnd % 36
        rnd = (rnd * 1103515245 + 12345) & 0x7fffffff
        h = 64 + rnd % 70
        if 420 < x < 640:
            h = 40 + rnd % 20
        top = 836 - h - 60
        c.fill([(x, top), (x + w, top), (x + w, 860), (x, 860)], INK, clip=dm)
        s = rnd
        for wy in range(int(top) + 14, 800, 20):
            for wx in range(x + 8, x + w - 10, 14):
                s = (s * 1103515245 + 12345) & 0x7fffffff
                if s % 6 == 0:
                    c.fill([(wx, wy), (wx + 7, wy), (wx + 7, wy + 9), (wx, wy + 9)], AMBER, clip=dm)
        x += w + 6


def operator(c):
    ex, ey = EYE
    # headset band over the lens
    band = arc_pts(ex, ey, 150, 150, 200, 340, 48)
    c.line(band, 30, INK)
    c.line(band, 18, TEAL)
    # the lens housing: ink bezel, steel ring, glowing amber-to-red iris
    c.fill(circle(ex, ey, 128), INK)
    c.fill(circle(ex, ey, 116), STEEL)
    c.fill(circle(ex, ey, 104), INK)
    c.fill(circle(ex, ey, 92), radial(ex - 14, ey - 16, 110, AMBER, ORANGE))
    c.line(arc_pts(ex, ey, 70, 70, 0, 360, 64), 4, ORANGE_D, alpha=0.7)
    c.fill(circle(ex, ey, 44), INK)
    c.fill(circle(ex - 26, ey - 28, 16), CREAM)
    c.fill(circle(ex + 30, ey + 30, 7), CREAM, alpha=0.9)
    # ear cups with duty lights
    for side in (-1, 1):
        x = ex + side * 150
        c.fill(rrect(x - 30, ey - 58, x + 30, ey + 58, 24), INK)
        c.fill(rrect(x - 21, ey - 49, x + 21, ey + 49, 17), TEAL)
        c.fill(circle(x, ey - 22, 7), AMBER)
    # mic boom curving in under the lens
    boom = smooth_open([(ex - 150, ey + 52), (ex - 134, ey + 122), (ex - 76, ey + 150), (ex - 30, ey + 148)], 10)
    c.line(boom, 18, INK)
    c.line(boom, 8, STEEL)
    c.fill(rrect(ex - 46, ey + 132, ex - 6, ey + 164, 14), INK)
    c.fill(rrect(ex - 40, ey + 138, ex - 12, ey + 158, 10), ORANGE)


def main():
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out, exist_ok=True)
    c = Canvas(W, H)
    card(c)
    border(c)
    lettering(c)
    dm = sky(c)
    moon(c, dm)
    city(c, dm)
    operator(c)
    size = save(c, os.path.join(out, 'entry.png'))
    print('wrote entry.png', size, 'bytes')


if __name__ == '__main__':
    main()
