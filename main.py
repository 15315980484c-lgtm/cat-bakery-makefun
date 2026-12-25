#!/usr/bin/env python3
"""A cat secretly running a Christmas bakery at night.

Pure-stdlib procedural illustration. Writes a 1024x1024 PNG.
No external assets, no readable text in the image.
"""
import math
import os
import struct
import zlib

W = H = 1024


def clamp(v):
    return max(0, min(255, int(v)))


def mix(a, b, t):
    return tuple(clamp(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Canvas:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, color):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def blend(self, x, y, color, alpha):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            for k in range(3):
                self.px[i + k] = clamp(self.px[i + k] * (1 - alpha) + color[k] * alpha)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, int(y0)), min(self.h, int(y1))):
            row = y * self.w * 3
            for x in range(max(0, int(x0)), min(self.w, int(x1))):
                i = row + x * 3
                self.px[i:i + 3] = bytes(color)

    def rounded(self, x0, y0, x1, y1, r, color):
        for y in range(int(y0), int(y1)):
            for x in range(int(x0), int(x1)):
                cx = min(max(x, x0 + r), x1 - r)
                cy = min(max(y, y0 + r), y1 - r)
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.set(x, y, color)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    if alpha >= 1:
                        self.set(x, y, color)
                    else:
                        self.blend(x, y, color, alpha)

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def polygon(self, pts, color, alpha=1.0):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                    if alpha >= 1:
                        self.set(x, y, color)
                    else:
                        self.blend(x, y, color, alpha)

    def line(self, x0, y0, x1, y1, color, width=3, alpha=1.0):
        steps = max(1, int(math.hypot(x1 - x0, y1 - y0)))
        r = max(1, width // 2)
        for s in range(steps + 1):
            t = s / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, color, alpha)

    def arc(self, cx, cy, r, a0, a1, color, width=3):
        steps = max(8, int(abs(a1 - a0) * r))
        prev = None
        for s in range(steps + 1):
            a = a0 + (a1 - a0) * s / steps
            p = (cx + r * math.cos(a), cy + r * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], color, width)
            prev = p


# Palette
WALL_TOP = (58, 34, 48)
WALL_BOT = (112, 62, 52)
FLOOR = (74, 44, 34)
WOOD = (122, 76, 44)
WOOD_D = (84, 50, 30)
WOOD_L = (160, 104, 60)
CREAM = (248, 232, 200)
FLOUR = (252, 246, 232)
BRICK = (142, 66, 48)
BRICK_D = (104, 44, 36)
FIRE = (255, 150, 40)
FIRE_Y = (255, 214, 92)
GREEN = (38, 104, 62)
GREEN_D = (26, 76, 48)
RED = (196, 44, 52)
GOLD = (238, 184, 74)
CAT = (238, 150, 72)
CAT_D = (196, 104, 44)
CAT_L = (252, 196, 130)
NIGHT = (18, 28, 64)
MOON = (250, 240, 200)


def draw_background(c):
    for y in range(H):
        t = y / H
        c.rect(0, y, W, y + 1, mix(WALL_TOP, WALL_BOT, t))
    # floor boards
    c.rect(0, 820, W, H, FLOOR)
    for i in range(9):
        x = i * 128
        c.line(x, 820, x - 90, H, (52, 30, 24), 4)
    for y in (862, 912, 968):
        c.line(0, y, W, y, (56, 33, 26), 3)
    # warm vignette glow centre
    for r in range(560, 80, -40):
        c.ellipse(512, 500, r, int(r * 0.82), (255, 190, 110), 0.045)


def draw_window(c):
    # arched moonlit window, upper left
    c.rounded(70, 92, 300, 430, 90, WOOD_D)
    c.rounded(88, 110, 282, 412, 76, NIGHT)
    for sx, sy in [(130, 160), (220, 140), (255, 230), (120, 300), (190, 200), (240, 330)]:
        c.circle(sx, sy, 4, (255, 255, 230))
        c.line(sx - 10, sy, sx + 10, sy, (200, 215, 255), 2)
        c.line(sx, sy - 10, sx, sy + 10, (200, 215, 255), 2)
    c.circle(228, 178, 38, MOON)
    c.circle(212, 166, 34, NIGHT)
    # snowy rooftops silhouette
    c.polygon([(88, 412), (88, 360), (150, 330), (205, 362), (282, 338), (282, 412)], (28, 38, 78))
    c.polygon([(88, 362), (150, 330), (205, 362), (190, 362), (150, 342), (104, 362)], (225, 235, 250))
    c.line(185, 112, 185, 412, WOOD_D, 10)
    c.line(90, 262, 280, 262, WOOD_D, 10)
    # sill with tiny plant + candle jar (no text)
    c.rounded(58, 424, 312, 452, 10, WOOD)
    c.polygon([(118, 424), (132, 392), (166, 392), (178, 424)], (150, 70, 50))
    for dx, dy in [(-18, -34), (0, -48), (20, -32)]:
        c.ellipse(148 + dx, 392 + dy, 16, 26, GREEN)
    c.rounded(226, 386, 262, 424, 8, (210, 170, 120))
    c.ellipse(244, 398, 10, 16, FIRE_Y)


def draw_oven(c):
    # big brick oven right side, glowing
    c.rounded(700, 250, 990, 800, 36, BRICK_D)
    c.rounded(716, 266, 974, 786, 28, BRICK)
    for row in range(9):
        y = 292 + row * 56
        c.line(724, y, 966, y, BRICK_D, 4)
        off = 60 if row % 2 else 0
        for x in range(760 + off, 970, 120):
            c.line(x, y, x, y + 52, BRICK_D, 4)
    # arched mouth
    c.ellipse(845, 520, 128, 150, (40, 18, 16))
    c.rect(717, 520, 973, 672, (40, 18, 16))
    c.ellipse(845, 535, 108, 128, (92, 32, 18))
    c.rect(737, 535, 953, 656, (92, 32, 18))
    # glow
    for r in range(150, 30, -24):
        c.ellipse(845, 560, r, int(r * 0.8), FIRE, 0.10)
    # logs
    c.line(770, 640, 900, 610, (70, 38, 22), 26)
    c.line(780, 612, 915, 642, (88, 48, 26), 24)
    c.circle(772, 640, 15, (196, 150, 100))
    c.circle(912, 642, 14, (196, 150, 100))
    # flames
    for cx, hgt, col in [(800, 120, FIRE), (845, 165, FIRE), (890, 115, FIRE),
                         (822, 92, FIRE_Y), (862, 105, FIRE_Y)]:
        c.polygon([(cx - 30, 638), (cx - 8, 638 - hgt * 0.55), (cx + 6, 638 - hgt),
                   (cx + 22, 638 - hgt * 0.5), (cx + 30, 638)], col)
    c.ellipse(845, 632, 78, 18, (255, 120, 30))
    # loaves baking on stone ledge
    c.rounded(724, 668, 966, 706, 12, (96, 78, 70))
    for cx in (782, 852, 918):
        c.ellipse(cx, 662, 42, 24, (214, 150, 78))
        c.line(cx - 18, 650, cx - 6, 642, (170, 108, 52), 5)
        c.line(cx + 2, 648, cx + 14, 640, (170, 108, 52), 5)
    # chimney pipe + hanging utensils
    c.rect(800, 150, 858, 262, (70, 58, 60))
    c.rect(790, 138, 868, 162, (52, 42, 46))
    # blank round sign shape (no text)
    c.circle(845, 332, 44, WOOD_L)
    c.circle(845, 332, 34, CREAM)
    c.ellipse(845, 332, 20, 13, (214, 150, 78))
    # two stockings hung on the oven front (shapes only, no text)
    for sx, col in [(742, RED), (948, GREEN)]:
        c.rounded(sx - 20, 392, sx + 20, 414, 7, CREAM)
        c.polygon([(sx - 17, 412), (sx + 17, 412), (sx + 17, 462),
                   (sx + 34, 480), (sx + 30, 502), (sx - 4, 502),
                   (sx - 17, 486)], col)
        c.circle(sx + 22, 492, 11, col)


def loaf(c, cx, cy, s=1.0, col=(216, 154, 82)):
    c.ellipse(cx, cy, int(46 * s), int(26 * s), col)
    c.ellipse(cx - int(8 * s), cy - int(8 * s), int(32 * s), int(15 * s), mix(col, (255, 225, 170), 0.45))
    for dx in (-20, 0, 20):
        c.line(cx + dx * s - 7 * s, cy - 12 * s, cx + dx * s + 6 * s, cy - 20 * s, (166, 104, 50), max(2, int(5 * s)))


def croissant(c, cx, cy, s=1.0):
    for dx, r in [(-38, 14), (-20, 20), (0, 24), (20, 20), (38, 14)]:
        c.ellipse(cx + dx * s, cy + abs(dx) * 0.22 * s, int(r * s), int(r * 0.78 * s), (222, 158, 76))
    c.ellipse(cx, cy - 8 * s, int(16 * s), int(9 * s), (246, 196, 116))


def gingerbread(c, cx, cy, s=1.0):
    col = (150, 88, 44)
    c.circle(cx, cy - 34 * s, int(18 * s), col)
    c.rounded(cx - 16 * s, cy - 18 * s, cx + 16 * s, cy + 30 * s, int(12 * s), col)
    c.line(cx - 14 * s, cy - 6 * s, cx - 38 * s, cy + 12 * s, col, int(15 * s))
    c.line(cx + 14 * s, cy - 6 * s, cx + 38 * s, cy + 12 * s, col, int(15 * s))
    c.line(cx - 8 * s, cy + 26 * s, cx - 22 * s, cy + 52 * s, col, int(16 * s))
    c.line(cx + 8 * s, cy + 26 * s, cx + 22 * s, cy + 52 * s, col, int(16 * s))
    c.circle(cx - 6 * s, cy - 38 * s, max(2, int(3 * s)), CREAM)
    c.circle(cx + 6 * s, cy - 38 * s, max(2, int(3 * s)), CREAM)
    c.arc(cx, cy - 34 * s, int(8 * s), 0.25, math.pi - 0.25, CREAM, 3)
    for dy in (-4, 10, 24):
        c.circle(cx, cy + dy * s, max(2, int(4 * s)), RED)


def draw_shelves(c):
    # centre-left shelves of bread / jars / gingerbread
    for y in (300, 452):
        c.rounded(330, y, 690, y + 22, 8, WOOD)
        c.polygon([(356, y + 22), (356, y + 52), (386, y + 22)], WOOD_D)
        c.polygon([(640, y + 22), (640, y + 52), (670, y + 22)], WOOD_D)
    loaf(c, 392, 272, 1.0)
    loaf(c, 492, 276, 0.88, (198, 132, 70))
    croissant(c, 592, 278, 1.0)
    # jars
    for cx, fill in [(368, (214, 90, 70)), (640, (240, 205, 140))]:
        c.rounded(cx - 26, 384, cx + 26, 452, 10, (196, 214, 210))
        c.rounded(cx - 21, 404, cx + 21, 448, 8, fill)
        c.rounded(cx - 28, 372, cx + 28, 390, 6, RED)
    gingerbread(c, 452, 398, 0.92)
    loaf(c, 552, 428, 0.82)
    croissant(c, 500, 292, 0.7)


def garland(c, pts, lights=True):
    # sagging garland through points (quadratic-ish sampling)
    path = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        for s in range(41):
            t = s / 40
            sag = math.sin(t * math.pi) * 46
            path.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag))
    for x, y in path[::2]:
        c.circle(x, y, 13, GREEN_D)
    for x, y in path[::3]:
        c.circle(x - 4, y - 5, 9, GREEN)
    cols = [RED, GOLD, (90, 180, 255), (255, 140, 190)]
    if lights:
        for i, (x, y) in enumerate(path[::7]):
            c.circle(x, y + 12, 16, cols[i % 4], 0.28)
            c.circle(x, y + 12, 7, cols[i % 4])
            c.circle(x - 2, y + 9, 2, (255, 255, 240))
    for i, (x, y) in enumerate(path[::11]):
        c.circle(x + 8, y - 2, 6, RED)


def draw_decor(c):
    garland(c, [(-10, 70), (260, 44), (530, 66), (800, 40), (1034, 72)])
    garland(c, [(330, 512), (510, 492), (690, 514)])
    # hanging lamps
    for cx in (420, 620):
        c.line(cx, 0, cx, 118, (40, 30, 30), 5)
        for r in range(120, 30, -22):
            c.circle(cx, 168, r, (255, 200, 110), 0.07)
        c.polygon([(cx - 52, 168), (cx - 18, 116), (cx + 18, 116), (cx + 52, 168)], (46, 92, 78))
        c.ellipse(cx, 172, 20, 14, FIRE_Y)
    # small Christmas tree, far left foreground
    c.rect(96, 760, 132, 826, WOOD_D)
    for cy, half in [(742, 108), (656, 88), (578, 64), (512, 40)]:
        c.polygon([(114 - half, cy), (114 + half, cy), (114, cy - 128)], GREEN_D)
        c.polygon([(114 - half + 14, cy - 8), (114 + half - 22, cy - 8), (114, cy - 116)], GREEN)
    # star (shape only)
    star = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = 30 if i % 2 == 0 else 13
        star.append((114 + r * math.cos(a), 402 + r * math.sin(a)))
    c.polygon(star, GOLD)
    cols = [RED, GOLD, (90, 180, 255), (255, 140, 190), CREAM]
    orns = [(84, 690), (146, 700), (114, 640), (72, 600), (158, 612), (96, 548),
            (140, 540), (114, 492), (60, 722), (170, 728)]
    for i, (x, y) in enumerate(orns):
        c.circle(x, y, 13, cols[i % 5], 0.30)
        c.circle(x, y, 8, cols[i % 5])
        c.circle(x - 3, y - 3, 2, (255, 255, 255))
    # presents under tree (blank ribbons, no text)
    for x, y, w, h, col in [(28, 826, 92, 64, RED), (128, 838, 84, 54, (52, 110, 150))]:
        c.rounded(x, y, x + w, y + h, 8, col)
        c.rect(x + w // 2 - 6, y, x + w // 2 + 6, y + h, GOLD)
        c.rect(x, y + h // 2 - 5, x + w, y + h // 2 + 5, GOLD)


def draw_counter(c):
    # long counter across lower middle
    c.rounded(196, 676, 760, 716, 14, WOOD_L)
    c.rect(212, 716, 744, 908, WOOD)
    for x in range(258, 740, 92):
        c.line(x, 726, x, 898, WOOD_D, 5)
    c.rounded(196, 884, 760, 912, 10, WOOD_D)
    # flour dust patches on top
    for cx, cy, rx in [(300, 694, 72), (470, 700, 96), (640, 692, 66), (392, 684, 44)]:
        c.ellipse(cx, cy, rx, 13, FLOUR, 0.85)
        c.ellipse(cx - 14, cy - 3, rx // 2, 8, (255, 255, 255), 0.8)
    # scattered flour specks (deterministic)
    seed = 7
    for _ in range(130):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = 220 + seed % 520
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = 680 + seed % 30
        c.circle(x, y, 2, FLOUR, 0.75)
    # paw prints in flour
    for cx, cy in [(286, 700), (338, 688), (612, 702), (664, 690)]:
        c.ellipse(cx, cy, 11, 8, (226, 205, 180))
        for dx in (-13, -4, 5, 13):
            c.ellipse(cx + dx, cy - 12, 4, 6, (226, 205, 180))
    # mixing bowl, rolling pin, eggs, tray of cookies
    c.polygon([(252, 646), (348, 646), (326, 692), (274, 692)], (74, 128, 150))
    c.ellipse(300, 646, 50, 13, (120, 178, 196))
    c.ellipse(300, 644, 40, 9, FLOUR)
    c.line(356, 668, 452, 652, (222, 182, 124), 24)
    c.line(340, 671, 360, 667, WOOD_D, 13)
    c.line(450, 652, 472, 648, WOOD_D, 13)
    for cx in (664, 694, 724):
        c.ellipse(cx, 668, 15, 19, (250, 238, 216))
    c.rounded(560, 642, 676, 670, 8, (150, 150, 158))
    for cx in (588, 624, 656):
        c.circle(cx, 648, 17, (196, 132, 72))
        for dx, dy in [(-6, -4), (5, 2), (0, -9)]:
            c.circle(cx + dx, 648 + dy, 3, (92, 52, 30))
    # hanging blank price-tag shapes under shelf edge (no text)
    for cx in (380, 510, 640):
        c.line(cx, 716, cx, 742, GOLD, 3)
        c.rounded(cx - 26, 742, cx + 26, 780, 8, CREAM)
        c.circle(cx, 752, 4, RED)


def draw_cat(c):
    # stool the cat stands on, in front of counter
    c.ellipse(478, 902, 118, 20, (0, 0, 0), 0.25)
    c.rounded(404, 838, 556, 866, 12, WOOD_L)
    for x in (424, 520):
        c.line(x, 862, x - 14, 952, WOOD_D, 18)
        c.line(x + 16, 862, x + 30, 952, WOOD_D, 18)
    c.line(416, 918, 548, 918, WOOD_D, 10)

    # tail curling around, striped
    pts = [(548, 790), (612, 812), (640, 762), (618, 706), (574, 690)]
    for i in range(len(pts) - 1):
        c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], CAT, 34)
    for x, y in [(618, 790), (634, 740), (600, 700)]:
        c.line(x - 12, y - 10, x + 12, y + 10, CAT_D, 10)
    c.circle(574, 690, 19, CAT_L)

    # body
    c.ellipse(480, 742, 92, 112, CAT)
    c.ellipse(480, 772, 62, 82, CAT_L)
    # apron (tiny, red trim, pocket shape only)
    c.polygon([(428, 682), (532, 682), (548, 826), (412, 826)], (250, 246, 238))
    c.line(428, 682, 412, 826, RED, 7)
    c.line(532, 682, 548, 826, RED, 7)
    c.line(412, 826, 548, 826, RED, 7)
    c.rounded(452, 762, 508, 808, 10, (238, 228, 210))
    c.line(452, 778, 508, 778, RED, 4)
    # apron straps + bow at back side
    c.line(440, 686, 452, 636, RED, 9)
    c.line(520, 686, 508, 636, RED, 9)
    c.polygon([(548, 742), (592, 720), (590, 762)], RED)
    c.polygon([(548, 742), (586, 776), (556, 786)], (168, 34, 44))

    # legs / feet on stool, flour on paws
    c.ellipse(438, 844, 34, 18, CAT)
    c.ellipse(524, 844, 34, 18, CAT)
    for cx in (438, 524):
        c.ellipse(cx, 838, 22, 10, FLOUR, 0.85)
        for dx in (-14, 0, 14):
            c.line(cx + dx, 846, cx + dx, 856, CAT_D, 3)

    # head
    c.circle(480, 586, 84, CAT)
    # ears
    c.polygon([(416, 540), (402, 462), (472, 508)], CAT)
    c.polygon([(544, 540), (558, 462), (488, 508)], CAT)
    c.polygon([(424, 526), (418, 484), (456, 512)], (250, 178, 168))
    c.polygon([(536, 526), (542, 484), (504, 512)], (250, 178, 168))
    # stripes
    for dx in (-34, 0, 34):
        c.line(480 + dx, 512, 480 + dx, 540, CAT_D, 8)
    c.line(404, 580, 434, 588, CAT_D, 8)
    c.line(556, 580, 526, 588, CAT_D, 8)
    # muzzle, nose, closed happy eyes (secret night shift contentment)
    c.ellipse(480, 626, 46, 32, CAT_L)
    c.polygon([(466, 612), (494, 612), (480, 628)], (214, 96, 110))
    c.arc(480, 626, 18, 0.15, math.pi - 0.15, (140, 70, 50), 4)
    c.arc(438, 588, 17, math.pi * 1.08, math.pi * 1.92, (70, 40, 30), 6)
    c.arc(522, 588, 17, math.pi * 1.08, math.pi * 1.92, (70, 40, 30), 6)
    c.ellipse(416, 616, 17, 10, (248, 160, 150), 0.65)
    c.ellipse(544, 616, 17, 10, (248, 160, 150), 0.65)
    # whiskers
    for dy in (-8, 2, 12):
        c.line(436, 620 + dy, 372, 612 + dy * 2, (255, 248, 235), 3)
        c.line(524, 620 + dy, 588, 612 + dy * 2, (255, 248, 235), 3)
    # flour smudge on cheek
    c.ellipse(528, 640, 16, 9, FLOUR, 0.8)

    # chef hat, slightly tilted, with red band
    c.ellipse(478, 496, 78, 30, (252, 250, 246))
    for cx, cy, r in [(428, 466, 40), (478, 442, 48), (528, 466, 40), (454, 452, 42), (504, 452, 42)]:
        c.circle(cx, cy, r, (252, 250, 246))
    for cx, cy, r in [(440, 478, 26), (520, 478, 26)]:
        c.circle(cx, cy, r, (232, 226, 216))
    c.rounded(404, 488, 552, 522, 14, (252, 250, 246))
    c.rect(404, 510, 552, 522, RED)
    # holly sprig tucked into the hat band
    c.ellipse(536, 500, 20, 9, GREEN)
    c.ellipse(522, 488, 9, 18, GREEN_D)
    for dx, dy in [(0, 0), (12, 6), (4, 12)]:
        c.circle(532 + dx, 506 + dy, 6, RED)
        c.circle(530 + dx, 504 + dy, 2, (255, 220, 220))

    # arms reaching to dough on counter + dough being kneaded
    c.ellipse(480, 676, 74, 30, (244, 220, 182))          # dough mound
    c.ellipse(462, 664, 44, 20, (252, 236, 204))
    c.ellipse(480, 668, 58, 16, FLOUR, 0.55)
    c.line(414, 706, 440, 664, CAT, 36)
    c.line(546, 706, 522, 664, CAT, 36)
    c.circle(442, 660, 24, CAT)
    c.circle(520, 660, 24, CAT)
    c.ellipse(442, 652, 18, 10, FLOUR, 0.9)
    c.ellipse(520, 652, 18, 10, FLOUR, 0.9)
    for cx in (442, 520):
        for dx in (-11, 0, 11):
            c.line(cx + dx, 668, cx + dx, 678, CAT_D, 3)


def draw_foreground(c):
    # flour sack left of counter (blank patch, no text)
    c.polygon([(238, 812), (330, 812), (344, 918), (224, 918)], (214, 190, 152))
    c.ellipse(284, 812, 48, 16, FLOUR)
    c.rounded(254, 848, 314, 892, 10, CREAM)
    c.ellipse(284, 870, 18, 12, (214, 150, 78))
    # crate of baguettes right foreground
    c.rounded(756, 852, 964, 946, 12, WOOD)
    for y in (882, 914):
        c.line(764, y, 956, y, WOOD_D, 6)
    for cx, tilt in [(800, -26), (856, -8), (912, 14)]:
        c.line(cx, 868, cx + tilt, 742, (222, 164, 88), 34)
        c.line(cx + tilt // 2 - 8, 800, cx + tilt // 2 + 8, 788, (176, 116, 56), 6)
        c.line(cx + tilt // 2 - 6, 766, cx + tilt // 2 + 9, 754, (176, 116, 56), 6)
    # warm light pools + soft shadows
    c.ellipse(480, 966, 300, 34, (0, 0, 0), 0.22)
    c.ellipse(845, 820, 170, 26, (255, 150, 60), 0.16)
    # gentle steam curls from oven loaves and bowl
    for bx, by in [(845, 620), (300, 628)]:
        for off in (-26, 0, 26):
            prev = None
            for s in range(31):
                t = s / 30
                x = bx + off + math.sin(t * 5.2 + off) * 12
                y = by - t * 92
                if prev:
                    c.line(prev[0], prev[1], x, y, (255, 244, 224), 5, 0.35)
                prev = (x, y)


def render():
    c = Canvas()
    draw_background(c)
    draw_window(c)
    draw_oven(c)
    draw_shelves(c)
    draw_decor(c)
    draw_counter(c)
    draw_cat(c)
    draw_foreground(c)
    return c


def png_bytes(c):
    raw = bytearray()
    stride = c.w * 3
    for y in range(c.h):
        raw.append(0)  # filter: none
        raw += c.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)  # 8-bit RGB
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    data = png_bytes(render())
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    targets = ["/output/entry.png", here]
    written = []
    for path in targets:
        try:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            with open(path, "wb") as f:
                f.write(data)
            os.chmod(path, 0o644)
            written.append(path)
        except OSError:
            continue
    if not written:
        raise SystemExit("could not write entry.png")
    print("wrote %s (%d bytes, %dx%d)" % (", ".join(written), len(data), W, H))


if __name__ == "__main__":
    main()
