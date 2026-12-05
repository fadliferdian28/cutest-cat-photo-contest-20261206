#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry.

Draws, entirely in code, a big-eyed cream-and-orange tabby kitten
peeking up at the viewer, front paws tucked together, on a soft warm
peach background. Standard library only: the PNG encoder below is
hand-rolled with zlib + struct, and every shape is painted onto a
plain bytearray canvas.

Run:  python3 main.py
Writes exactly one file: $MAKEFUN_OUTPUT_DIR/entry.png
(./output/entry.png when the variable is unset).
The picture is 1024 x 1024 and well under the 1 MiB gate.
"""

import os
import struct
import zlib

W = 1024
H = 1024


# ---------------------------------------------------------------- canvas
class Canvas:
    """A truecolour RGB canvas kept as one bytearray per scanline."""

    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.rows = [bytearray(w * 3) for _ in range(h)]

    def span(self, y, x0, x1, rgb):
        """Paint a horizontal run of pixels on row y, clipped."""
        if y < 0 or y >= self.h:
            return
        x0 = max(0, int(x0))
        x1 = min(self.w - 1, int(x1))
        if x1 < x0:
            return
        row = self.rows[y]
        paint = bytes(rgb) * (x1 - x0 + 1)
        row[x0 * 3:(x1 + 1) * 3] = paint

    def ellipse(self, cx, cy, rx, ry, rgb):
        """Fill an axis-aligned ellipse."""
        rx = float(rx)
        ry = float(ry)
        for y in range(int(cy - ry), int(cy + ry) + 1):
            dy = (y - cy) / ry
            if abs(dy) > 1.0:
                continue
            half = rx * (1.0 - dy * dy) ** 0.5
            self.span(y, cx - half, cx + half, rgb)

    def circle(self, cx, cy, r, rgb):
        self.ellipse(cx, cy, r, r, rgb)

    def poly(self, pts, rgb):
        """Fill a polygon with a simple scanline fill."""
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(self.h - 1, int(max(ys))) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            if len(xs) >= 2:
                xs.sort()
                self.span(y, xs[0], xs[-1], rgb)

    def line(self, x0, y0, x1, y1, rgb, thick=1):
        """A short straight line (Bresenham), with a little thickness."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            for oy in range(-(thick // 2), thick // 2 + 1):
                self.span(y + oy, x - thick // 2, x + thick // 2, rgb)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy


# ---------------------------------------------------------------- PNG out
def _chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(
        ">I", zlib.crc32(body) & 0xFFFFFFFF)


def write_png(path, canvas):
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    for row in canvas.rows:
        raw.append(0)          # filter 0: no filtering, rows stay smooth
        raw += row
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


# ---------------------------------------------------------------- palette
PEACH_TOP = (255, 214, 170)
PEACH_BOT = (255, 240, 214)
BOKEH = (255, 228, 196)
BOKEH_SOFT = (255, 238, 216)
FUR = (244, 183, 110)        # warm orange tabby
FUR_DARK = (226, 148, 74)    # tabby stripes
FUR_LIGHT = (253, 231, 196)  # muzzle, chest, ear fluff
PINK = (246, 158, 148)       # inner ears and nose
PINK_DEEP = (232, 120, 116)
EYE_AMBER = (176, 110, 34)
EYE_DARK = (58, 34, 16)
WHITE = (255, 255, 255)
BROWN = (122, 82, 52)        # whiskers and mouth lines
BLUSH = (248, 178, 150)


def paint_background(cv):
    """Warm vertical gradient, peach at the top fading to cream."""
    for y in range(H):
        t = y / (H - 1)
        rgb = tuple(
            int(PEACH_TOP[i] + (PEACH_BOT[i] - PEACH_TOP[i]) * t)
            for i in range(3))
        cv.rows[y] = bytearray(bytes(rgb) * W)
    # A few big, soft bokeh discs floating behind the kitten.
    for cx, cy, r, col in (
            (150, 150, 90, BOKEH), (880, 120, 70, BOKEH_SOFT),
            (930, 700, 110, BOKEH), (90, 760, 80, BOKEH_SOFT),
            (800, 880, 60, BOKEH), (220, 900, 55, BOKEH_SOFT)):
        cv.circle(cx, cy, r, col)
        cv.circle(cx, cy, int(r * 0.82), BOKEH_SOFT)


def paint_ears(cv):
    """Two soft triangles, orange outside, pink inside, behind the head."""
    # Left ear: a rounded triangle leaning outwards.
    cv.poly([(238, 300), (300, 128), (452, 268)], FUR)
    cv.poly([(276, 272), (312, 168), (414, 252)], PINK)
    cv.poly([(292, 252), (316, 196), (388, 240)], PINK_DEEP)
    # Right ear, mirrored.
    cv.poly([(786, 300), (724, 128), (572, 268)], FUR)
    cv.poly([(748, 272), (712, 168), (610, 252)], PINK)
    cv.poly([(732, 252), (708, 196), (636, 240)], PINK_DEEP)
    # A whisper of pale fur where each ear meets the head.
    cv.circle(300, 268, 18, FUR_LIGHT)
    cv.circle(724, 268, 18, FUR_LIGHT)


def paint_head(cv):
    """The big round kitten face, plus forehead tabby stripes."""
    cv.ellipse(512, 560, 330, 310, FUR)
    # Lighter cheeks and chin so the face reads soft and round.
    cv.ellipse(512, 660, 250, 190, FUR_LIGHT)
    cv.ellipse(512, 700, 190, 130, FUR_LIGHT)
    # Forehead stripes: three short soft bands fanning from the crown.
    for dx, tilt in ((-90, -18), (0, 0), (90, 18)):
        cv.poly([(512 + dx - 26, 300), (512 + dx + 26, 300),
                 (512 + dx + 16 + tilt, 380), (512 + dx - 16 + tilt, 380)],
                FUR_DARK)
    # Cheek stripes, faint, low on each side of the face.
    cv.poly([(210, 560), (268, 540), (276, 566), (224, 592)], FUR_DARK)
    cv.poly([(814, 560), (756, 540), (748, 566), (800, 592)], FUR_DARK)
    # Rosy blush under each eye.
    cv.ellipse(330, 620, 52, 26, BLUSH)
    cv.ellipse(694, 620, 52, 26, BLUSH)


def paint_eye(cv, cx, cy):
    """One huge glossy eye: amber ring, dark pupil, layered catchlights."""
    cv.circle(cx, cy, 86, WHITE)            # eye white, barely visible rim
    cv.circle(cx, cy, 78, EYE_AMBER)        # warm amber iris
    cv.circle(cx, cy, 62, (146, 88, 26))    # deeper amber toward the pupil
    cv.circle(cx, cy, 46, EYE_DARK)         # big dark pupil, the star
    # Catchlights: one large sparkle upper-left, one small one lower-right.
    cv.circle(cx - 24, cy - 26, 16, WHITE)
    cv.circle(cx - 14, cy - 16, 7, WHITE)
    cv.circle(cx + 22, cy + 24, 8, WHITE)
    # A thin dark rim keeps the eye round and crisp.
    for r in (78, 77):
        for a in range(0, 360, 2):
            import math
            x = int(cx + r * math.cos(math.radians(a)))
            y = int(cy + r * math.sin(math.radians(a)))
            cv.span(y, x, x, EYE_DARK)


def paint_face(cv):
    """Eyes, nose, mouth and whiskers."""
    paint_eye(cv, 384, 500)
    paint_eye(cv, 640, 500)
    # Tiny pink triangle nose, point down.
    cv.poly([(486, 612), (538, 612), (512, 644)], PINK)
    cv.poly([(494, 616), (530, 616), (512, 636)], PINK_DEEP)
    # Small mouth: two short curves meeting under the nose.
    cv.line(512, 646, 486, 668, BROWN, 3)
    cv.line(512, 646, 538, 668, BROWN, 3)
    cv.line(486, 668, 472, 662, BROWN, 3)
    cv.line(538, 668, 552, 662, BROWN, 3)
    # Delicate whiskers fanning from each cheek.
    for y0, y1 in ((600, 560), (624, 614), (648, 668)):
        cv.line(300, y0, 150, y1, WHITE, 2)
        cv.line(724, y0, 874, y1, WHITE, 2)


def paint_paws_and_yarn(cv):
    """Front paws tucked together at the bottom edge, yarn ball at right."""
    # A soft cream chest rising from the bottom of the frame.
    cv.ellipse(512, 1080, 300, 190, FUR_LIGHT)
    # Two round paws, toes suggested by short dark seams.
    cv.ellipse(452, 946, 78, 62, FUR)
    cv.ellipse(572, 946, 78, 62, FUR)
    cv.ellipse(452, 946, 62, 46, FUR_LIGHT)
    cv.ellipse(572, 946, 62, 46, FUR_LIGHT)
    for dx in (-22, 0, 22):
        cv.line(452 + dx, 926, 452 + dx, 968, FUR_DARK, 2)
        cv.line(572 + dx, 926, 572 + dx, 968, FUR_DARK, 2)
    # Tiny yarn ball beside the paws, wound threads as gentle arcs.
    cv.circle(838, 920, 52, (214, 112, 130))
    cv.circle(838, 920, 44, (232, 138, 152))
    for y0, sag in ((896, 10), (920, 0), (944, -10)):
        for x in range(800, 876, 4):
            yy = y0 + sag * (1 - ((x - 838) / 44.0) ** 2)
            cv.span(int(yy), x, x + 3, (190, 90, 108))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "./output"
    os.makedirs(out_dir, exist_ok=True)
    cv = Canvas(W, H)
    paint_background(cv)
    paint_ears(cv)
    paint_head(cv)
    paint_face(cv)
    paint_paws_and_yarn(cv)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, cv)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
