"""Render one poster image that sums up the world news of 4 December 2026.

Pure standard library: a tiny 5x7 pixel font, a raster canvas and a PNG
writer. The program is deterministic and needs no network; every headline
below was written for this entry and is baked in as data.
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

INK = (238, 240, 244)
PAPER = (10, 17, 34)
PANEL = (19, 30, 56)
PANEL_LINE = (52, 72, 110)
RED = (216, 49, 60)
AMBER = (245, 178, 49)
SKY = (96, 165, 250)
MINT = (52, 199, 150)
PALE = (168, 182, 205)

FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "(": ("...#.", "..#..", "..#..", "..#..", "..#..", "..#..", "...#."),
    ")": (".#...", "..#..", "..#..", "..#..", "..#..", "..#..", ".#..."),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
}

DATE_LINE = "FRIDAY 4 DECEMBER 2026"
MASTHEAD = "THE WORLD IN ONE DAY"
LEAD_TAG = "TOP STORY - RUSSIA"
LEAD_HEAD = "BLAST AT NUCLEAR RESEARCH CENTRE KILLS FIVE"
LEAD_BODY = (
    "A fire and explosion tore through the Sarov weapons research site. "
    "Officials insist radiation levels stayed normal and nothing leaked."
)

STORIES = [
    ("EUROPE", SKY, "DEADLY STRIKES ROCK KYIV AS LONDON AND PARIS CALL MOSCOW'S LEAKED LEADERS' CALL A FAKE"),
    ("AMERICAS", MINT, "VENEZUELA'S GONZALEZ LANDS IN CARACAS, ENDING TWO YEARS OF EXILE"),
    ("CARIBBEAN", AMBER, "HAITIAN AND SALVADORAN FORCES BREACH A GANG STRONGHOLD NEAR THE CAPITAL"),
    ("CLIMATE", SKY, "UN WARNS THE STRONGEST EL NINO ON RECORD WILL LAST WELL INTO NEXT YEAR"),
    ("TECH", MINT, "NVIDIA CHIEF JENSEN HUANG GRILLED BY US SENATORS OVER CHINA CHIP SALES"),
    ("HISTORY", AMBER, "AFTER 134 YEARS, FRANCE SENDS HOME SIX PEOPLE ONCE SHOWN IN A PARIS HUMAN ZOO"),
    ("MIDEAST", SKY, "EISENKOT EDGES TOWARD FORMING A NEW GOVERNMENT IN ISRAEL"),
    ("N AMERICA", MINT, "CANADA ADMITS IT WILL MISS ITS CLIMATE TARGETS AND PIVOTS TO AN INVESTMENT PLAN"),
    ("MONEY", AMBER, "THE WORLD NOW COUNTS 3,000 BILLIONAIRES HOLDING NEARLY $20 TRILLION"),
]

FOOTER = "NINE MORE STORIES FROM EVERY CONTINENT - ALL FROM ONE DAY: 4 DECEMBER 2026"


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(max(0, y), min(self.h, y + h)):
            base = (yy * self.w) * 3
            for xx in range(max(0, x), min(self.w, x + w)):
                i = base + xx * 3
                self.px[i:i + 3] = bytes(color)

    def frame(self, x, y, w, h, color, t=2):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row_i, row in enumerate(glyph):
                for col_i, cell in enumerate(row):
                    if cell == "#":
                        self.rect(cx + col_i * scale, y + row_i * scale, scale, scale, color)
            cx += 6 * scale
        return cx

    def text_width(self, s, scale):
        return max(0, len(s) * 6 * scale - scale)

    def wrap(self, s, scale, max_w):
        words = s.split()
        lines = []
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if self.text_width(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def save_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    blob = b"\x89PNG\r\n\x1a\n"
    blob += chunk(b"IHDR", ihdr)
    blob += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    blob += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(blob)
    return len(blob)


def render():
    cv = Canvas(WIDTH, HEIGHT, PAPER)
    cv.rect(0, 0, WIDTH, 14, RED)
    cv.text(48, 40, "ONE DAY OF WORLD NEWS, DRAWN AS ONE PICTURE", 3, PALE)
    cv.text(48, 84, MASTHEAD, 9, INK)
    cv.text(48, 168, DATE_LINE, 6, AMBER)
    cv.rect(48, 226, WIDTH - 96, 3, PANEL_LINE)

    # Lead story panel.
    cv.rect(48, 252, WIDTH - 96, 218, PANEL)
    cv.frame(48, 252, WIDTH - 96, 218, PANEL_LINE, 2)
    cv.rect(48, 252, 10, 218, RED)
    cv.text(84, 276, LEAD_TAG, 3, RED)
    ly = 312
    for line in cv.wrap(LEAD_HEAD, 6, WIDTH - 190):
        cv.text(84, ly, line, 6, INK)
        ly += 52
    for line in cv.wrap(LEAD_BODY, 3, WIDTH - 190):
        cv.text(84, ly + 6, line, 3, PALE)
        ly += 30

    # Story rows.
    y = 500
    for tag, color, head in STORIES:
        cv.rect(48, y, WIDTH - 96, 50, PANEL)
        cv.rect(48, y, 10, 50, color)
        cv.text(76, y + 8, tag, 2, color)
        lines = cv.wrap(head, 3, WIDTH - 340)
        hy = y + 6
        for line in lines[:2]:
            cv.text(268, hy, line, 3, INK)
            hy += 24
        y += 56

    cv.rect(48, y + 6, WIDTH - 96, 3, PANEL_LINE)
    cv.text(48, y + 22, FOOTER, 3, PALE)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    try:
        os.chmod(out_dir, 0o755)
    except OSError:
        pass
    path = os.path.join(out_dir, "entry.png")
    size = save_png(render(), path)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    print("wrote", path, size, "bytes")


if __name__ == "__main__":
    main()
