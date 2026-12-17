"""Writes entry.png: a retro-futuristic embroidered mission patch for an
autonomous night-shift AI operator. Pure standard library."""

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

NAVY = hexc('0C1530')
INK = hexc('070B1A')
CREAM = hexc('F6EAD0')
AMBER = hexc('FFB01F')
AMBER_D = hexc('C9780E')
RED = hexc('EF5B2B')
TEAL = hexc('2FC2B0')
TEAL_D = hexc('1D7F86')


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
    # a screen-printed paper card
    c.full(radial(512, 470, 760, hexc('F1E6CD'), hexc('D9C9A6')))
    c.fill(circle(CX + 10, CY + 18, 462), hexc('3B2E1A'), alpha=0.45, blur=22)


def border(c):
    c.fill(circle(CX, CY, 462), AMBER)
    # merrowed stitching around the edge
    for i in range(240):
        a = 2 * math.pi * i / 240
        r0, r1 = 434, 458
        p0 = (CX + r0 * math.cos(a), CY + r0 * math.sin(a))
        p1 = (CX + r1 * math.cos(a + 0.012), CY + r1 * math.sin(a + 0.012))
        c.line([p0, p1], 3.2, AMBER_D, alpha=0.55)
    c.fill(circle(CX, CY, 432), INK)
    c.fill(circle(CX, CY, 424), NAVY)


def lettering(c):
    top = arc_text_strokes('NIGHT SHIFT OPERATOR', CX, CY, 377, 50, spacing=1.45, top=True)
    bot = arc_text_strokes('AUTONOMOUS AI', CX, CY, 377, 50, spacing=1.7, top=False)
    cs = []
    for pl in top + bot:
        cs += stroke(pl, 11.5)
    c.fill(cs, CREAM)
    for a in (180, 0):
        x = CX + 378 * math.cos(math.radians(a))
        y = CY + 378 * math.sin(math.radians(a))
        c.fill(star5(x, y, 22), AMBER)


def scene(c):
    disc = circle(CX, CY, 322)
    c.fill(disc, CREAM)
    inner = circle(CX, CY, 310)
    dm = c.fill(inner, stops((0, 202), (0, 822), [hexc('0B1230'), hexc('122352'), hexc('1F5E78')]))
    # halftone glow rising from the horizon
    for gy in range(470, 840, 16):
        for gx in range(200, 830, 16):
            ox = 8 if (gy // 16) % 2 else 0
            x, y = gx + ox, gy
            t = (y - 470) / 360
            r = 1.0 + 5.2 * t * t
            if (x - CX) ** 2 + (y - CY) ** 2 < 305 ** 2:
                c.fill(circle(x, y, r, 10), TEAL, alpha=0.55, clip=dm)
    # stars
    for x, y, r in ((300, 470, 9), (640, 270, 12), (700, 380, 8), (760, 470, 10),
                    (590, 236, 6), (330, 560, 6), (735, 300, 5), (268, 410, 5)):
        c.fill(star4(x, y, r), CREAM, clip=dm)
    # crescent moon
    moon = c.mask(circle(392, 345, 104))
    bite = c.mask(circle(440, 318, 94))
    c.paint_mask(subtract(moon, bite), AMBER)
    return dm


def orbit_pts(front):
    pts = []
    for i in range(0, 181):
        t = math.radians(i) if front else math.radians(180 + i)
        pts.append((292 * math.cos(t), 74 * math.sin(t)))
    return transform([(CX + x, OY + y) for x, y in pts], rot=-12, ox=CX, oy=OY)


OY = 540


def orbit(c, front, clip):
    pts = orbit_pts(front)
    c.line(pts, 13, RED, clip=clip)


def robot(c, dm):
    # suit torso with a bold ink outline
    sh = [(372, 860), (378, 700), (396, 652), (440, 616), (584, 616), (628, 652),
          (646, 700), (652, 860)]
    sh = smooth_open(sh, 10)
    c.line(sh, 14, INK, clip=dm)
    sm = c.fill(sh, TEAL_D, clip=dm)
    c.fill(sh, TEAL, clip=intersect(sm, c.mask([(360, 600), (470, 600), (470, 880), (360, 880)])))
    # a chest badge: the operator's on-duty light
    c.fill(circle(578, 716, 22), INK, clip=sm)
    c.fill(circle(578, 716, 15), AMBER, clip=sm)
    c.fill(circle(574, 712, 5), CREAM, clip=sm)
    # collar ring and neck
    c.fill(ellipse(512, 616, 72, 20), INK)
    c.fill(ellipse(512, 612, 62, 14), CREAM)
    c.fill(rrect(484, 548, 540, 612, 10), INK)
    c.fill(rrect(490, 548, 534, 608, 8), hexc('8A99A8'))
    c.line([(490, 568), (534, 568)], 4, hexc('5C6C7C'))
    c.line([(490, 588), (534, 588)], 4, hexc('5C6C7C'))
    # antenna with a star-bright tip
    c.line([(512, 390), (512, 312)], 15, INK)
    c.line([(512, 390), (512, 314)], 8, CREAM)
    c.fill(star4(512, 300, 30), INK)
    c.fill(star4(512, 300, 24), AMBER)
    # helmet: flat screen-print shading, a hard-edged shadow on one side
    c.fill(rrect(400, 374, 624, 568, 76), INK)
    helm = rrect(408, 382, 616, 560, 70)
    hm = c.fill(helm, CREAM)
    c.fill(transform(helm, dx=40, dy=0), hexc('D8C7A0'), clip=hm)
    # headset band, ear cups and mic boom
    band = arc_pts(512, 470, 128, 122, 196, 344, 40)
    c.line(band, 15, INK)
    c.line(band, 9, TEAL)
    for x in (392, 632):
        c.fill(rrect(x - 20, 428, x + 20, 516, 16), INK)
        c.fill(rrect(x - 14, 434, x + 14, 510, 12), TEAL)
    boom = smooth_open([(386, 500), (398, 548), (440, 566), (470, 562)], 8)
    c.line(boom, 9, INK)
    c.fill(rrect(462, 551, 490, 573, 10), RED)
    # visor with one wide-awake lens
    vm = c.fill(rrect(430, 424, 594, 516, 44), INK)
    c.line([(442, 470), (582, 470)], 3, TEAL, alpha=0.6, clip=vm)
    c.fill(circle(512, 470, 40), AMBER, alpha=0.5, blur=10, clip=vm)
    c.fill(circle(512, 470, 33), AMBER)
    c.fill(circle(512, 470, 22), RED)
    c.fill(circle(512, 470, 12), INK)
    c.fill(circle(503, 461, 6), CREAM)


def city(c, dm):
    rnd = 7
    x = 196
    blds = []
    while x < 830:
        rnd = (rnd * 1103515245 + 12345) & 0x7fffffff
        w = 34 + rnd % 40
        rnd = (rnd * 1103515245 + 12345) & 0x7fffffff
        h = 70 + rnd % 90
        if 430 < x < 600:
            h = 48 + rnd % 26
        elif x < 370 or x > 650:
            h += 36
        blds.append((x, w, h, rnd))
        x += w + 4
    for x, w, h, seed in blds:
        top = 830 - h - 40
        c.fill([(x, top), (x + w, top), (x + w, 840), (x, 840)], INK, clip=dm)
        s = seed
        for wy in range(int(top) + 12, 800, 18):
            for wx in range(x + 7, x + w - 8, 12):
                s = (s * 1103515245 + 12345) & 0x7fffffff
                if s % 7 == 0:
                    c.fill([(wx, wy), (wx + 6, wy), (wx + 6, wy + 8), (wx, wy + 8)], AMBER, clip=dm)


def main():
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out, exist_ok=True)
    c = Canvas(W, H)
    card(c)
    border(c)
    lettering(c)
    dm = scene(c)
    city(c, dm)
    orbit(c, False, dm)
    robot(c, dm)
    orbit(c, True, None)
    size = save(c, os.path.join(out, 'entry.png'))
    print('wrote entry.png', size, 'bytes')


if __name__ == '__main__':
    main()
