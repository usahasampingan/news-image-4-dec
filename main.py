#!/usr/bin/env python3
"""Sum up 4 December 2026's world news in one image.

Pure Python 3 standard library only (no PIL, no network). Draws a
newspaper front page -- masthead with the date, five story panels with
a drawn pictogram, a short headline and a two-line summary each -- and
writes it as a deterministic PNG to /output/entry.png (or
$MAKEFUN_OUTPUT_DIR/entry.png).

Gate: PNG, at most 1 MiB and 1024x1024 px, byte-identical across runs.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap font, 7 rows of 5 bits each, '#' = ink.
FONT = {
    'A': (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'B': ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    'C': (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    'D': ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    'E': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    'F': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    'G': (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    'H': ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'I': ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    'J': ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    'K': ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    'L': ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    'M': ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    'N': ("#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"),
    'O': (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'P': ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    'Q': (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    'R': ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    'S': (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    'T': ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    'U': ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'V': ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    'W': ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    'X': ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    'Y': ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    'Z': ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    '0': (" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "),
    '1': ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    '2': (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    '3': ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    '4': ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    '5': ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    '6': (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    '7': ("#####", "    #", "   # ", "  #  ", "  #  ", "  #  ", "  #  "),
    '8': (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    '9': (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    ' ': ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    ',': ("     ", "     ", "     ", "     ", " ##  ", " ##  ", " #   "),
    '.': ("     ", "     ", "     ", "     ", "     ", "     ", " ##  "),
    ':': ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    ';': ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", " #   "),
    "'": ("  #  ", "  #  ", "  #  ", "     ", "     ", "     ", "     "),
    '"': (" # # ", " # # ", " # # ", "     ", "     ", "     ", "     "),
    '-': ("     ", "     ", "     ", " ### ", "     ", "     ", "     "),
    '/': ("    #", "    #", "   # ", "  #  ", " #   ", "#    ", "#    "),
    '(': ("   ##", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   ##"),
    ')': ("##   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", "##   "),
    '!': ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    '?': (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    '&': (" ### ", "#   #", "# #  ", " #   ", "# # #", "#  # ", " ## #"),
    '%': ("##  #", "## # ", "   # ", "  #  ", " #   ", "# ## ", "#  ##"),
    '+': ("     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "),
    '=': ("     ", "     ", "#####", "     ", "#####", "     ", "     "),
}

# ---------------------------------------------------------------- canvas
PAPER = (247, 243, 234)
INK = (20, 20, 20)
NAVY = (20, 33, 61)
GOLD = (201, 162, 39)
GREY = (90, 90, 90)
WHITE = (255, 255, 255)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def disc(self, cx, cy, r, c):
        self.circle(cx, cy, r, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def text(self, x, y, s, scale, c):
        """Draw uppercase ASCII text; returns width in px."""
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '#':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx - x - scale  # width without trailing space

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_center(self, y, s, scale, c):
        w = self.text_w(s, scale)
        self.text((self.w - w) // 2, y, s, scale, c)


def wrap(s, scale, max_w):
    """Greedy word wrap; returns list of lines fitting max_w px."""
    words, lines, cur = s.split(' '), [], ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if Canvas(1, 1, PAPER).text_w(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- icons
def icon_venezuela(cv, x, y, s):
    # Venezuelan flag: yellow / blue / red stripes + white star.
    cv.rect(x, y, s, s // 3, (252, 209, 22))
    cv.rect(x, y + s // 3, s, s // 3, (0, 56, 147))
    cv.rect(x, y + 2 * s // 3, s, s - 2 * s // 3, (207, 20, 43))
    cx, cy = x + s // 2, y + s // 2
    cv.disc(cx, cy, 12, WHITE)


def icon_kyiv(cv, x, y, s):
    # City skyline at dusk + orange blast starburst.
    cv.rect(x, y, s, s, (38, 48, 74))
    for bx, bw, bh in ((8, 26, 70), (40, 22, 95), (68, 30, 60),
                       (104, 24, 88), (132, 18, 55)):
        cv.rect(x + bx, y + s - bh - 8, bw, bh, (16, 22, 40))
        for wy in range(y + s - bh + 6, y + s - 10, 18):
            cv.rect(x + bx + 5, wy, 6, 8, (255, 214, 90))
    cx, cy = x + s - 42, y + 40
    for ang in range(0, 360, 30):
        import math
        r = 34
        x1 = cx + int(r * math.cos(math.radians(ang)))
        y1 = cy + int(r * math.sin(math.radians(ang)))
        cv.line(cx, cy, x1, y1, (255, 140, 30))
    cv.disc(cx, cy, 14, (255, 180, 40))


def icon_nvidia(cv, x, y, s):
    # A chip: dark green board, green die, gold pins.
    cv.rect(x, y, s, s, (10, 40, 18))
    for i in range(6):
        px = x + 18 + i * 20
        cv.rect(px, y + 6, 8, 14, (201, 162, 39))
        cv.rect(px, y + s - 20, 8, 14, (201, 162, 39))
        py = y + 18 + i * 20
        cv.rect(x + 6, py, 14, 8, (201, 162, 39))
        cv.rect(x + s - 20, py, 14, 8, (201, 162, 39))
    cv.rect(x + 34, y + 34, s - 68, s - 68, (34, 139, 34))
    cv.rect(x + 52, y + 52, s - 104, s - 104, (118, 185, 0))
    cv.text(x + 58, y + 66, "AI", 2, (10, 40, 18))


def icon_gaza(cv, x, y, s):
    # Teal sky, white dove (body + wing + head), sand ground.
    cv.rect(x, y, s, s, (0, 128, 128))
    cv.rect(x, y + s - 26, s, 26, (222, 196, 140))
    cx, cy = x + s // 2 - 6, y + s // 2 - 6
    cv.disc(cx, cy, 26, WHITE)                       # body
    cv.disc(cx + 30, cy - 20, 11, WHITE)             # head
    cv.rect(cx + 34, cy - 14, 16, 5, (255, 140, 30))  # beak
    for dx, dy in ((-24, -26), (-8, -34), (8, -30)):
        for t in (0, 1, 2):
            cv.line(cx + dx, cy + dy + t, cx + dx + 22, cy + dy - 12 + t, WHITE)
            cv.line(cx + dx + 22, cy + dy - 12 + t,
                    cx + dx + 34, cy + dy + 2 + t, WHITE)


def icon_eu(cv, x, y, s):
    # EU flag: blue field, ring of 12 gold stars.
    import math
    cv.rect(x, y, s, s, (0, 51, 153))
    cx, cy = x + s // 2, y + s // 2
    for i in range(12):
        ang = math.radians(i * 30 - 90)
        sx = cx + int(48 * math.cos(ang))
        sy = cy + int(48 * math.sin(ang))
        cv.disc(sx, sy, 6, (255, 204, 0))


# ---------------------------------------------------------------- stories
# (headline, summary line 1, summary line 2, icon fn, accent colour)
STORIES = [
    ("GONZALEZ GOES HOME",
     "Exiled leader Edmundo Gonzalez returns",
     "home after two years, greeted by Machado.",
     icon_venezuela, (207, 20, 43)),
    ("KYIV UNDER FIRE",
     "Russian strikes kill eight in Ukraine;",
     "Germany summons envoy, sends missiles.",
     icon_kyiv, (255, 140, 30)),
    ("NVIDIA CHIPS SMUGGLED",
     "CEO Jensen Huang tells the US Senate",
     "Nvidia chips were smuggled into China.",
     icon_nvidia, (34, 139, 34)),
    ("GAZA FORCE OF 500",
     "About 500 international troops will",
     "deploy to Gaza within two months.",
     icon_gaza, (0, 128, 128)),
    ("EU CUTS ASYLUM PLAN",
     "EU states agree 30,000 relocations",
     "for 2027, below the 35,000 proposed.",
     icon_eu, (0, 51, 153)),
]


def draw():
    cv = Canvas(W, H, PAPER)

    # Masthead.
    cv.rect(0, 0, W, 118, NAVY)
    cv.text_center(16, "THE WORLD IN ONE PAGE", 5, WHITE)
    cv.text_center(66, "FRIDAY, 4 DECEMBER 2026", 3, GOLD)
    cv.rect(0, 118, W, 4, GOLD)

    # Story rows.
    y = 130
    row_h, gap = 164, 8
    for headline, l1, l2, icon, accent in STORIES:
        cv.rect(0, y, 8, row_h, accent)
        cv.rect(20, y + 7, 150, 150, (255, 255, 255))
        icon(cv, 20, y + 7, 150)
        cv.text(190, y + 16, headline, 5, INK)
        cv.text(190, y + 66, l1, 3, (40, 40, 40))
        cv.text(190, y + 94, l2, 3, (40, 40, 40))
        cv.rect(190, y + 132, 810, 3, (210, 205, 190))
        y += row_h + gap

    # Footer.
    cv.text_center(982, "SOURCES: BBC - EURONEWS - AL JAZEERA - REUTERS", 2, GREY)
    return cv


# ---------------------------------------------------------------- png
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def encode_png(cv):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(draw())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png)


if __name__ == "__main__":
    main()
