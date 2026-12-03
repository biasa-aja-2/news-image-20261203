"""The World in One Day - Thursday, 3 December 2026.

A one-page newspaper drawn entirely in pure Python (standard library
only): a 1024x1024 front page summing up the day's world news. No
image files, no network, no fonts on disk. Every glyph comes from a
hand-built 5x7 dot font, every picture is painted from rectangles,
lines, circles and triangles, and the PNG is encoded by hand with
zlib. The program is deterministic: two runs write byte-identical
files. It writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (22, 20, 16)
RED = (172, 32, 22)
NAVY = (28, 56, 92)
TEAL = (14, 112, 104)
GOLD = (178, 130, 18)
GREY = (112, 106, 94)
LIGHT = (233, 227, 213)
SKY = (176, 206, 224)
SUN = (234, 166, 30)
GREEN = (46, 110, 58)
BROWN = (122, 84, 48)

# ---------------------------------------------------------------- font
# A 5x7 dot font, drawn from scratch for this page. Each glyph is
# seven rows of five dots; "#" is ink, "." is blank. Rows are joined
# with "|" so a glyph is one short string.

FONT = {
    "A": ".###.|#...#|#...#|#####|#...#|#...#|#...#",
    "B": "####.|#...#|#...#|####.|#...#|#...#|####.",
    "C": ".####|#....|#....|#....|#....|#....|.####",
    "D": "####.|#...#|#...#|#...#|#...#|#...#|####.",
    "E": "#####|#....|#....|####.|#....|#....|#####",
    "F": "#####|#....|#....|####.|#....|#....|#....",
    "G": ".####|#....|#....|#.###|#...#|#...#|.###.",
    "H": "#...#|#...#|#...#|#####|#...#|#...#|#...#",
    "I": "#####|..#..|..#..|..#..|..#..|..#..|#####",
    "J": "..###|...#.|...#.|...#.|...#.|#..#.|.##..",
    "K": "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#",
    "L": "#....|#....|#....|#....|#....|#....|#####",
    "M": "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#",
    "N": "#...#|##..#|#.#.#|#..##|#...#|#...#|#...#",
    "O": ".###.|#...#|#...#|#...#|#...#|#...#|.###.",
    "P": "####.|#...#|#...#|####.|#....|#....|#....",
    "Q": ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#",
    "R": "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
    "S": ".####|#....|#....|.###.|....#|....#|####.",
    "T": "#####|..#..|..#..|..#..|..#..|..#..|..#..",
    "U": "#...#|#...#|#...#|#...#|#...#|#...#|.###.",
    "V": "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
    "W": "#...#|#...#|#...#|#.#.#|#.#.#|##.##|#...#",
    "X": "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
    "Y": "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..",
    "Z": "#####|....#|...#.|..#..|.#...|#....|#####",
    "a": ".....|.....|.###.|....#|.####|#...#|.###.",
    "b": "#....|#....|####.|#...#|#...#|#...#|####.",
    "c": ".....|.....|.####|#....|#....|#....|.####",
    "d": "....#|....#|.####|#...#|#...#|#...#|.####",
    "e": ".....|.....|.###.|#...#|#####|#....|.###.",
    "f": "..##.|.#...|.#...|####.|.#...|.#...|.#...",
    "g": ".....|.####|#...#|#...#|.####|....#|.###.",
    "h": "#....|#....|####.|#...#|#...#|#...#|#...#",
    "i": "..#..|.....|.##..|..#..|..#..|..#..|.###.",
    "j": "...#.|.....|..##.|...#.|...#.|...#.|.##..",
    "k": "#....|#....|#..#.|#.#..|##...|#.#..|#..#.",
    "l": ".##..|..#..|..#..|..#..|..#..|..#..|.###.",
    "m": ".....|.....|##.#.|#.#.#|#.#.#|#.#.#|#.#.#",
    "n": ".....|.....|####.|#...#|#...#|#...#|#...#",
    "o": ".....|.....|.###.|#...#|#...#|#...#|.###.",
    "p": ".....|.....|####.|#...#|#...#|####.|#....",
    "q": ".....|.....|.####|#...#|#...#|.####|....#",
    "r": ".....|.....|#.##.|##..#|#....|#....|#....",
    "s": ".....|.....|.####|#....|.###.|....#|####.",
    "t": ".#...|.#...|####.|.#...|.#...|.#...|..##.",
    "u": ".....|.....|#...#|#...#|#...#|#...#|.###.",
    "v": ".....|.....|#...#|#...#|#...#|.#.#.|..#..",
    "w": ".....|.....|#...#|#...#|#.#.#|#.#.#|.#.#.",
    "x": ".....|.....|#...#|.#.#.|..#..|.#.#.|#...#",
    "y": ".....|#...#|#...#|.#.#.|..#..|..#..|..#..",
    "z": ".....|.....|#####|...#.|..#..|.#...|#####",
    "0": ".###.|#...#|#..##|#.#.#|##..#|#...#|.###.",
    "1": "..#..|.##..|..#..|..#..|..#..|..#..|.###.",
    "2": ".###.|#...#|....#|...#.|..#..|.#...|#####",
    "3": "####.|....#|....#|.###.|....#|....#|####.",
    "4": "...#.|..##.|.#.#.|#..#.|#####|...#.|...#.",
    "5": "#####|#....|####.|....#|....#|#...#|.###.",
    "6": ".###.|#....|#....|####.|#...#|#...#|.###.",
    "7": "#####|....#|...#.|...#.|..#..|..#..|..#..",
    "8": ".###.|#...#|#...#|.###.|#...#|#...#|.###.",
    "9": ".###.|#...#|#...#|.####|....#|....#|.###.",
    " ": ".....|.....|.....|.....|.....|.....|.....",
    ".": ".....|.....|.....|.....|.....|.##..|.##..",
    ",": ".....|.....|.....|.....|.....|.##..|.#...",
    ":": ".....|.##..|.##..|.....|.##..|.##..|.....",
    ";": ".....|.##..|.##..|.....|.##..|.#...|.....",
    "'": "..#..|..#..|.#...|.....|.....|.....|.....",
    '"': ".#.#.|.#.#.|.....|.....|.....|.....|.....",
    "!": "..#..|..#..|..#..|..#..|..#..|.....|.##..",
    "?": ".###.|#...#|....#|...#.|..#..|.....|..#..",
    "-": ".....|.....|.....|#####|.....|.....|.....",
    "(": "...#.|..#..|.#...|.#...|.#...|..#..|...#.",
    ")": ".#...|..#..|...#.|...#.|...#.|..#..|.#...",
    "/": "....#|....#|...#.|...#.|..#..|.#...|#....",
    "%": "#...#|#..#.|...#.|..#..|.#...|#..#.|#...#",
    "$": "..#..|.####|#.#..|.###.|..#.#|####.|..#..",
    "&": ".###.|#...#|#...#|.#...|#.#.#|#..#.|.##.#",
    "+": ".....|..#..|..#..|#####|..#..|..#..|.....",
    "=": ".....|.....|#####|.....|#####|.....|.....",
    "*": ".....|.#.#.|..#..|#####|..#..|.#.#.|.....",
    "#": ".#.#.|.#.#.|#####|.#.#.|#####|.#.#.|.#.#.",
    "@": ".###.|#...#|#.###|#.#.#|#.###|#....|.###.",
    "_": ".....|.....|.....|.....|.....|.....|#####",
    "[": ".###.|.#...|.#...|.#...|.#...|.#...|.###.",
    "]": ".###.|...#.|...#.|...#.|...#.|...#.|.###.",
    "<": "...#.|..#..|.#...|#....|.#...|..#..|...#.",
    ">": ".#...|..#..|...#.|....#|...#.|..#..|.#...",
    "|": "..#..|..#..|..#..|..#..|..#..|..#..|..#..",
    "\\": "#....|.#...|..#..|...#.|....#|.....|.....",
    "~": ".....|.....|.##.#|#.#.#|.....|.....|.....",
    "^": "..#..|.#.#.|.....|.....|.....|.....|.....",
    "{": "...#.|..#..|..#..|.##..|..#..|..#..|...#.",
    "}": ".#...|..#..|..#..|..##.|..#..|..#..|.#...",
    "Q2": ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#",
}

GLYPHS = {k: v.split("|") for k, v in FONT.items() if k != "Q2"}


def text_w(text, scale):
    """Pixel width of one line of text at a scale."""
    return len(text) * 6 * scale - scale


# ---------------------------------------------------------------- canvas
class Canvas:
    """A 1024x1024 RGB pixel buffer with small drawing verbs."""

    def __init__(self):
        self.px = bytearray(PAPER * W * H)

    def dot(self, x, y, col):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(col)

    def bar(self, x, y, w, h, col):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(W, x + w), min(H, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(col) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * W + x0) * 3
            self.px[i:i + len(row)] = row

    def frame(self, x, y, w, h, col, t=1):
        self.bar(x, y, w, t, col)
        self.bar(x, y + h - t, w, t, col)
        self.bar(x, y, t, h, col)
        self.bar(x + w - t, y, t, h, col)

    def line(self, x0, y0, x1, y1, col):
        """Bresenham line."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.dot(x0, y0, col)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, col):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.dot(xx, yy, col)

    def ring(self, cx, cy, r, col, t=2):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - t) ** 2 <= d2 <= r * r:
                    self.dot(xx, yy, col)

    def tri(self, ax, ay, bx, by, cx, cy, col):
        """Filled triangle, scanline fill."""
        pts = sorted([(ax, ay), (bx, by), (cx, cy)], key=lambda p: p[1])
        (x0, y0), (x1, y1), (x2, y2) = pts
        if y0 == y2:
            return

        def edge(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)

        for y in range(y0, y2 + 1):
            if y < y1:
                xa = edge(x0, y0, x1, y1, y)
                xb = edge(x0, y0, x2, y2, y)
            else:
                xa = edge(x1, y1, x2, y2, y)
                xb = edge(x0, y0, x2, y2, y)
            lo, hi = sorted([int(round(xa)), int(round(xb))])
            for xx in range(lo, hi + 1):
                self.dot(xx, y, col)

    def glyph(self, ch, x, y, scale, col, bold=False):
        rows = GLYPHS.get(ch)
        if rows is None:
            rows = GLYPHS["?"]
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "#":
                    self.bar(x + rx * scale, y + ry * scale,
                             scale, scale, col)
                    if bold and scale >= 2:
                        self.bar(x + rx * scale + 1, y + ry * scale,
                                 scale - 1, scale, col)

    def put(self, text, x, y, scale, col, bold=False):
        """Draw one line; return its pixel width."""
        cx = x
        for ch in text:
            self.glyph(ch, cx, y, scale, col, bold)
            cx += 6 * scale
        return cx - x - scale

    def centre(self, text, cx, y, scale, col, bold=False):
        self.put(text, cx - text_w(text, scale) // 2, y, scale, col, bold)

    def para(self, text, x, y, width, scale, col, pitch=None, bold=False):
        """Word-wrap into lines; return y after the last line."""
        if pitch is None:
            pitch = 7 * scale + 2
        lines = []
        cur = ""
        for wd in text.split(" "):
            trial = wd if not cur else cur + " " + wd
            if text_w(trial, scale) <= width or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        for ln in lines:
            self.put(ln, x, y, scale, col, bold)
            y += pitch
        return y


# ------------------------------------------------------------------- png
def write_png(cv, path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        i = y * W * 3
        raw += cv.px[i:i + W * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)
    os.chmod(path, 0o644)
    return len(png)


# ------------------------------------------------------------ pictures
# Each scene is painted inside a box (x, y, w, h) with flat shapes:
# sky, ground, buildings, people, bursts, flags. Nothing is loaded
# from disk; every picture is drawn by the code below.

def scene_capitol(cv, x, y, w, h):
    """US Capitol dome over a crowd, for the Epstein-bill lead."""
    cv.bar(x, y, w, h, SKY)
    cv.disc(x + w - 40, y + 22, 14, SUN)
    cv.bar(x, y + h - 26, w, 26, (96, 128, 84))
    # dome
    cx = x + w // 2
    cv.bar(cx - 58, y + h - 78, 116, 52, (232, 228, 216))
    cv.bar(cx - 46, y + h - 96, 92, 20, (232, 228, 216))
    cv.tri(cx - 46, y + h - 96, cx + 46, y + h - 96, cx, y + h - 128, (232, 228, 216))
    cv.bar(cx - 3, y + h - 140, 6, 14, (232, 228, 216))
    cv.disc(cx, y + h - 142, 4, GOLD)
    # columns
    for i in range(6):
        cv.bar(cx - 52 + i * 20, y + h - 72, 8, 46, (210, 204, 190))
    # wings
    cv.bar(x + 8, y + h - 62, 52, 36, (232, 228, 216))
    cv.bar(x + w - 60, y + h - 62, 52, 36, (232, 228, 216))
    # flags
    cv.line(x + 22, y + h - 62, x + 22, y + h - 92, INK)
    cv.bar(x + 22, y + h - 92, 22, 12, RED)
    cv.line(x + w - 22, y + h - 62, x + w - 22, y + h - 92, INK)
    cv.bar(x + w - 44, y + h - 92, 22, 12, NAVY)
    # crowd
    for i in range(9):
        px = x + 16 + i * 34
        cv.disc(px, y + h - 18, 5, INK)
        cv.bar(px - 6, y + h - 13, 12, 13, (52, 52, 58) if i % 2 else (120, 40, 30))


def scene_train(cv, x, y, w, h):
    """Armoured train rolling to the Great Hall of the People."""
    cv.bar(x, y, w, h, (198, 44, 38))
    cv.disc(x + w - 34, y + 24, 13, SUN)
    cv.bar(x, y + h - 30, w, 30, (70, 60, 52))
    # Great Hall silhouette
    cv.bar(x + w - 150, y + 34, 130, h - 64, (236, 214, 170))
    cv.tri(x + w - 150, y + 34, x + w - 20, y + 34, x + w - 85, y + 12, (236, 214, 170))
    for i in range(5):
        cv.bar(x + w - 140 + i * 26, y + 58, 10, h - 88, (200, 172, 120))
    cv.bar(x + w - 150, y + h - 34, 130, 4, GOLD)
    # train
    ty = y + h - 66
    cv.bar(x + 12, ty, w - 190, 30, (34, 110, 66))
    cv.bar(x + 12, ty, w - 190, 6, GOLD)
    for i in range(5):
        cv.bar(x + 24 + i * 52, ty + 10, 30, 12, SKY)
    cv.disc(x + 30, ty + 32, 8, INK)
    cv.disc(x + w - 210, ty + 32, 8, INK)
    # rails
    cv.bar(x, ty + 42, w - 160, 3, INK)
    # red carpet
    cv.bar(x + w - 150, y + h - 34, 130, 4, RED)


def scene_un(cv, x, y, w, h):
    """UN flag blue field, olive branches, broken rooftops below."""
    cv.bar(x, y, w, h, (64, 110, 178))
    # globe
    cx, cy = x + w // 2, y + h // 2 - 14
    cv.ring(cx, cy, 34, (240, 240, 230), 3)
    cv.bar(cx - 26, cy - 4, 52, 3, (240, 240, 230))
    cv.bar(cx - 20, cy - 20, 40, 3, (240, 240, 230))
    cv.bar(cx - 20, cy + 16, 40, 3, (240, 240, 230))
    cv.line(cx, cy - 32, cx, cy + 32, (240, 240, 230))
    # olive branches
    for s in (-1, 1):
        for i in range(4):
            cv.disc(cx + s * (44 + i * 8), cy - 18 + i * 10, 4, (150, 190, 120))
    # ruined rooftops at the bottom
    cv.bar(x, y + h - 18, w, 18, (52, 48, 44))
    for i in range(4):
        bx = x + 10 + i * 74
        cv.tri(bx, y + h - 18, bx + 34, y + h - 18, bx + 17, y + h - 44, (120, 52, 40))
    cv.bar(x + 30, y + h - 40, 10, 22, (200, 190, 170))
    cv.bar(x + 120, y + h - 34, 10, 16, (200, 190, 170))


def scene_legends(cv, x, y, w, h):
    """Two candles, a rising stock line and a film reel."""
    cv.bar(x, y, w, h, (34, 34, 44))
    # candles
    for i, cx in enumerate((x + w // 4, x + 3 * w // 4)):
        cv.bar(cx - 12, y + 46, 24, h - 70, (240, 232, 210))
        cv.bar(cx - 12, y + 46, 24, 6, (210, 200, 170))
        cv.disc(cx, y + 36, 7, SUN)
        cv.disc(cx, y + 36, 3, (255, 240, 180))
    # rising chart between them
    cv.line(x + w // 2 - 30, y + h - 30, x + w // 2 - 10, y + h - 52, (120, 200, 130))
    cv.line(x + w // 2 - 10, y + h - 52, x + w // 2 + 8, y + h - 44, (120, 200, 130))
    cv.line(x + w // 2 + 8, y + h - 44, x + w // 2 + 30, y + h - 66, (120, 200, 130))
    # film reel top right
    cv.ring(x + w - 30, y + 24, 12, (200, 200, 200), 3)
    for dx, dy in ((-6, -6), (6, -6), (-6, 6), (6, 6)):
        cv.disc(x + w - 30 + dx, y + 24 + dy, 3, (200, 200, 200))
    cv.disc(x + w - 30, y + 24, 3, (200, 200, 200))


def scene_boat(cv, x, y, w, h):
    """Overcrowded boat on a rough Atlantic swell."""
    cv.bar(x, y, w, h, SKY)
    cv.disc(x + 30, y + 20, 12, SUN)
    # sea
    cv.bar(x, y + h - 44, w, 44, (30, 80, 130))
    for i in range(3):
        cv.bar(x + i * 90 + 20, y + h - 34 + i * 8, 60, 4, (150, 200, 230))
    # hull
    bx, by = x + w // 2 - 90, y + h - 78
    cv.tri(bx, by, bx + 180, by, bx + 160, by + 34, (120, 60, 30))
    cv.tri(bx, by, bx + 180, by, bx + 20, by + 34, (120, 60, 30))
    cv.bar(bx + 8, by - 6, 164, 6, (90, 44, 24))
    # crowd of heads
    for i in range(11):
        cv.disc(bx + 16 + i * 15, by - 14, 5, INK if i % 3 else (90, 60, 40))
    # waves breaking
    cv.line(x + 10, y + h - 10, x + 60, y + h - 26, (220, 235, 245))
    cv.line(x + w - 60, y + h - 12, x + w - 10, y + h - 28, (220, 235, 245))


def scene_quake(cv, x, y, w, h):
    """Seismograph trace over cracked ground."""
    cv.bar(x, y, w, h, (232, 224, 200))
    cv.bar(x, y + h - 34, w, 34, (140, 110, 70))
    # seismograph paper
    cv.bar(x + 10, y + 12, w - 20, h - 60, (250, 248, 240))
    cv.frame(x + 10, y + 12, w - 20, h - 60, GREY)
    mid = y + 12 + (h - 60) // 2
    cv.line(x + 12, mid, x + 40, mid, RED)
    pts = [(40, 0), (55, -18), (70, 14), (85, -26), (100, 20), (115, -8),
           (130, 30), (145, -34), (160, 22), (175, -10), (190, 6), (205, 0)]
    px = x + 12
    for i, (dx, dy) in enumerate(pts):
        nx = x + 12 + dx
        ny = mid + dy
        if i:
            ox, oy = x + 12 + pts[i - 1][0], mid + pts[i - 1][1]
            cv.line(ox, oy, nx, ny, RED)
        px = nx
    cv.line(px, mid, x + w - 12, mid, RED)
    # cracks in the ground
    cv.line(x + 30, y + h - 34, x + 50, y + h - 8, INK)
    cv.line(x + 50, y + h - 8, x + 44, y + h - 2, INK)
    cv.line(x + w - 60, y + h - 34, x + w - 40, y + h - 10, INK)
    # leaning building
    cv.bar(x + w - 70, y + h - 58, 34, 24, (180, 150, 120))
    cv.tri(x + w - 70, y + h - 58, x + w - 36, y + h - 58, x + w - 53, y + h - 72, (150, 60, 40))


def scene_bridge(cv, x, y, w, h):
    """Wildlife crossing over ten lanes of freeway."""
    cv.bar(x, y, w, h, SKY)
    cv.disc(x + w - 30, y + 20, 12, SUN)
    # hills
    cv.tri(x, y + h - 40, x + w // 2, y + h - 40, x + w // 4, y + h - 78, GREEN)
    cv.tri(x + w // 2, y + h - 40, x + w, y + h - 40, x + 3 * w // 4, y + h - 74, GREEN)
    # freeway
    cv.bar(x, y + h - 40, w, 40, (60, 60, 64))
    for i in range(4):
        cv.bar(x + 8, y + h - 32 + i * 9, w - 16, 2, (240, 220, 80))
    # cars
    for i, cx in enumerate((x + 30, x + w // 2 + 40, x + w - 60)):
        cv.bar(cx, y + h - 30 + (i % 2) * 10, 26, 8, (200, 60, 50) if i % 2 else (60, 120, 200))
    # the bridge
    bx = x + w // 2 - 70
    cv.bar(bx, y + 30, 140, 14, (150, 120, 70))
    cv.bar(bx, y + 44, 140, 6, (120, 96, 56))
    cv.bar(bx, y + 30, 6, 52, (120, 96, 56))
    cv.bar(bx + 134, y + 30, 6, 52, (120, 96, 56))
    for i in range(5):
        cv.disc(bx + 20 + i * 25, y + 28, 4, GREEN)
    # coyote crossing
    cx, cy = x + w // 2, y + 26
    cv.bar(cx - 14, cy - 4, 28, 8, (150, 110, 70))
    cv.disc(cx + 16, cy - 6, 6, (150, 110, 70))
    cv.tri(cx + 20, cy - 10, cx + 26, cy - 8, cx + 20, cy - 4, (150, 110, 70))
    cv.line(cx - 14, cy - 2, cx - 22, cy - 10, (150, 110, 70))
    cv.bar(cx - 10, cy + 4, 4, 8, (150, 110, 70))
    cv.bar(cx + 6, cy + 4, 4, 8, (150, 110, 70))


# ------------------------------------------------------------ mini icons
def icon_ballot(cv, x, y, s):
    cv.bar(x, y, s, s, (250, 248, 240))
    cv.frame(x, y, s, s, INK)
    cv.bar(x + s // 4, y + s // 2, s // 2, 2, RED)
    cv.bar(x + s // 2, y + s // 4, 2, s // 2, RED)


def icon_globe(cv, x, y, s):
    cv.ring(x + s // 2, y + s // 2, s // 2, NAVY, 2)
    cv.bar(x + 2, y + s // 2 - 1, s - 4, 2, NAVY)
    cv.line(x + s // 2, y + 1, x + s // 2, y + s - 1, NAVY)


def icon_leaf(cv, x, y, s):
    cv.tri(x, y + s, x + s, y + s, x + s // 2, y, GREEN)
    cv.line(x + s // 2, y + 2, x + s // 2, y + s - 1, (30, 70, 40))


# ---------------------------------------------------------------- content
# Stories verified against live reporting of 3 December 2026
# (Reuters, AP, BBC, CNN, WSJ, The Times, USA Today, Oxford UP).
# The paper carries the day's editions: events of 1-2 December as
# reported on 3 December, led by the Senate's Wednesday passage.

LEAD_HEAD = "CONGRESS SENDS EPSTEIN BILL TO TRUMP"
LEAD_TEXT = ("The Senate passes it by unanimous consent on Wednesday, a day "
             "after the House voted 419-4. Survivors, states and Congress "
             "could soon sue the Justice Dept. over 3m withheld files.")

FEATURES = [
    ("KIM'S LAST DAY IN BEIJING",
     "Kim Jong Un wraps up his first state visit to China since 1982. "
     "Xi pledges 'unwavering support' after a 21-gun salute and a "
     "two-hour summit at the Great Hall of the People.",
     scene_train),
    ("UN: WAR CRIMES IN LEBANON",
     "The UN rights office finds 'reasonable grounds' Israel committed "
     "war crimes: 60 villages razed, 1m displaced, 4,389 killed since "
     "March. Hezbollah's attacks on civilians are cited too.",
     scene_un),
    ("TWO LEGENDS, GONE IN A DAY",
     "Warren Buffett, 96, the Oracle of Omaha, and Sir Michael Caine, "
     "93, both die on Tuesday. Tributes pour in from markets to movie "
     "houses; Berkshire shares still rise on Wednesday.",
     scene_legends),
    ("224 FEARED DEAD OFF MAURITANIA",
     "A migrant boat from Senegal capsizes near Nouadhibou: 395 aboard, "
     "171 survive. The toll is disputed as families in Bargny wait for "
     "news of the missing.",
     scene_boat),
    ("MEXICO SHAKEN, NO LIVES LOST",
     "A M6.8 quake rattles Chiapas and Mexico City on Monday morning. "
     "No deaths or major damage are reported, officials say.",
     scene_quake),
    ("A BRIDGE FOR THE WILD",
     "The world's largest wildlife crossing opens over LA's US 101. "
     "Coyotes are already strolling the $114m span, built for the "
     "mountain lions cut off by the freeway.",
     scene_bridge),
]

# (group title, icon, [(headline, detail), ...]) - 24 briefs
BRIEF_GROUPS = [
    ("AMERICAS & POLITICS", icon_ballot, [
        ("TRUMP SEEKS $1.5TN DEFENCE BUDGET",
         "Urges Congress to approve a record budget."),
        ("SYRIA GETS US MILITARY AID",
         "Trump clears Damascus to receive American arms."),
        ("SCHUMER KEEPS SENATE TOP JOB",
         "Survives a leadership challenge in the Senate."),
        ("CALIFORNIA SUES KALSHI",
         "State calls it illegal sports betting."),
        ("LA BRACES FOR FLOODING",
         "Winter storm brings flash-flood warnings."),
        ("EPSTEIN ESTATE SETTLEMENT",
         "Judge approves a $35m deal with accusers."),
        ("MILEY CYRUS MARRIES",
         "Singer weds drummer Maxx Morando in California."),
        ("IND NZ TEST DRAWN",
         "Second Test drawn; series 0-0, Rahul top scorer."),
    ]),
    ("EUROPE & MIDDLE EAST", icon_globe, [
        ("RUBIO WARNS OF SPILLOVER",
         "Warns the war could spread, with grave dangers."),
        ("GERMANY'S SPACE SHIELD",
         "Berlin plans a EUR 6.7bn space defence package."),
        ("ISRAEL RAZES SETTLER OUTPOSTS",
         "Army demolishes six outposts in rare crackdown."),
        ("EISENKOT NEARS THE TOP",
         "Ex-general close to forming a coalition as PM."),
        ("TWO MSF STAFF KILLED",
         "Israeli strike hits a Gaza clinic, MSF says."),
        ("HEZBOLLAH PROTESTS IN BEIRUT",
         "Supporters rally for a second evening."),
        ("BBC OPENS REVIEW",
         "Broadcaster to examine its Israel-Palestine coverage."),
        ("CYPRUS JOINS SCHENGEN",
         "EU approves Cyprus entry to the passport-free zone."),
    ]),
    ("ASIA, AFRICA & THE PLANET", icon_leaf, [
        ("INDIA REDRAWS ITS MAP",
         "Lok Sabha passes bill: 850 seats, 33% for women."),
        ("SUDAN PEACE GROUP LOSES UAE",
         "Abu Dhabi pulls out as efforts to end the war falter."),
        ("41 ELEPHANTS DIE IN BOTSWANA",
         "Broken pump leaves Kalahari herds dying of thirst."),
        ("NOVEMBER BREAKS 2C",
         "First month ever 2C above pre-industrial levels."),
        ("MYANMAR BUS CRASH KILLS 24",
         "Students and staff among the dead."),
        ("'SLOPAGANDA' IS WORD OF 2026",
         "Oxford picks the AI-propaganda blend as its word."),
        ("SENEGAL VS TIKTOK",
         "Dakar asks the app to remove migrant-boat videos."),
        ("BREAD MAKES HERITAGE LIST",
         "Jerusalem bread wins UNESCO heritage status."),
    ]),
]

FOOTER_ITEMS = [
    ("NOBEL BODY CHIEF OUT",
     "Peace Prize committee head gets no new term."),
    ("ASSAD AIDE EXTRADITED",
     "Bassam Hassan sent to France over chemical attacks."),
    ("RUSSIA BLAMES ALBANIA COAST",
     "Moscow says Ukraine used it for attacks off Libya."),
    ("UN CHIEF RACE STUCK",
     "Vote deadlocked; Ecuador's Espinosa pulls out."),
]


# ------------------------------------------------------------------ layout
def masthead(cv):
    cv.bar(0, 0, W, H, PAPER)
    cv.bar(0, 0, W, 4, RED)
    cv.centre("THE WORLD IN ONE DAY", W // 2, 18, 4, INK, bold=True)
    cv.centre("THURSDAY, 3 DECEMBER 2026", W // 2, 58, 2, RED, bold=True)
    cv.centre("Every story that mattered, on one page  -  Price: one careful look",
              W // 2, 88, 1, GREY)
    cv.bar(20, 110, W - 40, 2, INK)
    cv.bar(20, 114, W - 40, 1, INK)


def lead(cv):
    y = 126
    cv.put("LEAD STORY", 24, y, 1, RED, bold=True)
    y = cv.para(LEAD_HEAD, 24, y + 14, 600, 3, INK, bold=True)
    y = cv.para(LEAD_TEXT, 24, y + 6, 600, 1, INK)
    cv.put("WASHINGTON - The bill now heads to the President's desk.",
           24, y + 4, 1, GREY)
    scene_capitol(cv, 648, 126, 328, 168)
    cv.frame(648, 126, 328, 168, INK)
    cv.put("THE CAPITOL, WASHINGTON", 648, 298, 1, GREY)
    cv.bar(20, 314, W - 40, 2, INK)


def features(cv):
    x0, gap = 20, 16
    cw = (W - 40 - 2 * gap) // 3
    for row in range(2):
        y = 326 + row * 198
        for col in range(3):
            head, text, scene = FEATURES[row * 3 + col]
            x = x0 + col * (cw + gap)
            cv.frame(x, y, cw, 186, INK)
            scene(cv, x + 1, y + 1, cw - 2, 84)
            cv.bar(x, y + 85, cw, 1, INK)
            hy = cv.para(head, x + 8, y + 92, cw - 16, 2, RED, bold=True)
            cv.para(text, x + 8, hy + 2, cw - 16, 1, INK)
    cv.bar(20, 724, W - 40, 2, INK)


def briefs(cv):
    y = 728
    cv.put("THE DAY IN BRIEF", 24, y, 2, INK, bold=True)
    cv.put("24 more stories from the wires", 24, y + 20, 1, GREY)
    y += 40
    x0, gap = 20, 16
    cw = (W - 40 - 2 * gap) // 3
    for col, (title, icon, items) in enumerate(BRIEF_GROUPS):
        x = x0 + col * (cw + gap)
        icon(cv, x, y, 14)
        cv.put(title, x + 20, y + 3, 1, NAVY, bold=True)
        cv.bar(x, y + 18, cw, 1, NAVY)
        by = y + 22
        for head, detail in items:
            by = cv.para(head, x, by, cw, 1, INK, pitch=8, bold=True)
            by = cv.para(detail, x, by + 1, cw, 1, GREY, pitch=8)
            by += 2
    cv.bar(20, 948, W - 40, 2, INK)


def footer(cv):
    y = 958
    x0, gap = 20, 12
    cw = (W - 40 - 3 * gap) // 4
    for col, (head, detail) in enumerate(FOOTER_ITEMS):
        x = x0 + col * (cw + gap)
        fy = cv.para(head, x, y, cw, 1, RED, bold=True)
        cv.para(detail, x, fy + 1, cw, 1, INK)
    cv.bar(20, 1000, W - 40, 1, GREY)
    cv.put("Sources: Reuters, AP, BBC, CNN, WSJ, The Times, USA Today, Oxford UP.",
           24, 1008, 1, GREY)


def build():
    cv = Canvas()
    masthead(cv)
    lead(cv)
    features(cv)
    briefs(cv)
    footer(cv)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    cv = build()
    write_png(cv, os.path.join(outdir, "entry.png"))


if __name__ == "__main__":
    main()
