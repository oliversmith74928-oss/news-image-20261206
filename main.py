#!/usr/bin/env python3
"""Draw the front page of THE WORLD TODAY for Sunday 6 December 2026.

Pure Python standard library. Writes exactly one image, entry.png
(1024x1024 PNG), to MAKEFUN_OUTPUT_DIR. Deterministic: two runs
produce byte-identical output. No network, no files read.
"""
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 242, 231)
INK = (17, 17, 17)
RED = (176, 42, 30)
BLUE = (31, 78, 121)
DARKBLUE = (16, 42, 68)
GOLD = (212, 160, 60)
WHITE = (255, 255, 255)
GREY = (90, 90, 90)

# 5x7 bitmap font, one row per string, '1' = ink.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        for i in range(w * h):
            self.px[i * 3] = bg[0]
            self.px[i * 3 + 1] = bg[1]
            self.px[i * 3 + 2] = bg[2]

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=False):
        import math
        if fill:
            for yy in range(cy - r, cy + r + 1):
                half = int(math.sqrt(max(0, r * r - (yy - cy) ** 2)))
                for xx in range(cx - half, cx + half + 1):
                    self.set(xx, yy, c)
        else:
            for deg in range(360):
                import math
                a = math.radians(deg)
                self.set(cx + int(r * math.cos(a)), cy + int(r * math.sin(a)), c)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def centered(self, y, s, scale, c):
        x = (self.w - self.text_width(s, scale)) // 2
        self.text(x, y, s, scale, c)


def wrap(s, scale, max_w):
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if len(trial) * 6 * scale - scale <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw():
    cv = Canvas(W, H, PAPER)
    # outer border
    cv.rect(0, 0, W, 6, INK)
    cv.rect(0, H - 6, W, 6, INK)
    cv.rect(0, 0, 6, H, INK)
    cv.rect(W - 6, 0, 6, H, INK)

    # masthead
    cv.centered(26, "THE WORLD TODAY", 7, INK)
    cv.hline(40, 92, W - 80, INK, 3)
    cv.centered(104, "SUNDAY 6 DECEMBER 2026", 3, RED)
    cv.hline(40, 138, W - 80, INK, 3)
    cv.hline(40, 144, W - 80, INK, 1)

    # lead headline
    cv.text(40, 162, "FORT HOOD SHOOTER", 4, INK)
    cv.text(40, 198, "EXECUTED BY FIRING SQUAD", 4, RED)

    # lead deck
    deck = ("NIDAL HASAN, WHO KILLED 13 IN THE 2009 FORT HOOD SHOOTING, "
            "WAS EXECUTED BY FIRING SQUAD ON 5 DECEMBER - THE FIRST U.S. "
            "MILITARY EXECUTION IN 65 YEARS. PRESIDENT TRUMP CALLED IT "
            "AN ACT OF JUSTICE.")
    y = 244
    for line in wrap(deck, 2, W - 80):
        cv.text(40, y, line, 2, INK)
        y += 19

    # picture panel: globe over a skyline
    px0, py0, pw, ph = 40, 330, W - 80, 190
    cv.rect(px0, py0, pw, ph, DARKBLUE)
    # stars
    for sx, sy in [(90, 350), (150, 370), (880, 345), (930, 380),
                   (700, 355), (620, 385), (480, 345), (60, 420)]:
        cv.rect(sx, sy, 3, 3, GOLD)
    # sun (kept clear of the skyline)
    cv.circle(852, 382, 30, GOLD, fill=True)
    # skyline
    import math
    base = py0 + ph
    heights = [70, 110, 55, 130, 85, 60, 120, 75, 95, 50, 115, 65]
    bx = px0 + 300
    for i, hh in enumerate(heights):
        bw = 48
        cv.rect(bx, base - hh, bw, hh, (10, 26, 44))
        for wy in range(base - hh + 10, base - 8, 18):
            for wx in range(bx + 8, bx + bw - 6, 14):
                cv.rect(wx, wy, 5, 7, GOLD)
        bx += bw + 4
    # globe
    gx, gy, gr = 190, py0 + 95, 78
    cv.circle(gx, gy, gr, (120, 180, 220), fill=True)
    cv.circle(gx, gy, gr, WHITE)
    for k in range(-2, 3):
        rx = int(gr * abs(k) / 3) if k else 1
        for deg in range(360):
            a = math.radians(deg)
            xx = gx + int(rx * math.cos(a))
            yy = gy + int(gr * math.sin(a))
            if (xx - gx) ** 2 + (yy - gy) ** 2 <= gr * gr:
                cv.set(xx, yy, WHITE)
    for k in (-1, 0, 1):
        yy = gy + k * gr // 2
        half = int(math.sqrt(max(0, gr * gr - (yy - gy) ** 2)))
        cv.hline(gx - half, yy, half * 2, WHITE)
    # caption strip
    cv.rect(px0, py0 + ph - 30, pw, 30, INK)
    cv.centered(py0 + ph - 23,
                "THE WORLD IN ONE DAY - SUNDAY 6 DECEMBER 2026", 2, WHITE)

    # briefs: two columns, three rows
    briefs = [
        ("CHINA TUNNEL FIRE KILLS 26",
         "Deadliest road tunnel fire on record, in eastern China."),
        ("FIVE TANKERS HIT IN THE STRAIT OF HORMUZ",
         "Explosions and fires at sea; a US F-16 went down, its pilot rescued."),
        ("REKO DIQ MINE ATTACK: 8 KILLED",
         "Militants storm Barrick's copper-gold mine in Pakistan; hostages freed."),
        ("600,000 RUSSIAN TROOPS KILLED",
         "UK spy chief gives the toll from the war in Ukraine."),
        ("TRUMP DEFENDS FOREIGN POLICY",
         "Reagan Library speech; Mike Waltz named press secretary."),
        ("FRANCE TO HALVE RUSSIAN VISAS",
         "Also: Man Utd end 11-game winless run; Lula has skin lesion removed; Gaza floods threaten families in tents."),
    ]
    col_x = [40, 522]
    row_y = [548, 688, 828]
    for i, (head, body) in enumerate(briefs):
        x = col_x[i % 2]
        y = row_y[i // 2]
        cv.hline(x, y, 462, RED, 3)
        hy = y + 12
        for line in wrap(head, 3, 462):
            cv.text(x, hy, line, 3, INK)
            hy += 27
        by = hy + 4
        for line in wrap(body, 2, 462):
            cv.text(x, by, line, 2, GREY)
            by += 18

    # footer
    cv.hline(40, 972, W - 80, INK, 1)
    cv.centered(984, "THE WORLD TODAY - SUNDAY 6 DECEMBER 2026", 2, INK)
    return cv


def write_png(cv, path):
    raw = bytearray()
    stride = W * 3
    for yy in range(H):
        raw.append(0)
        raw += cv.px[yy * stride:(yy + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    cv = draw()
    write_png(cv, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
