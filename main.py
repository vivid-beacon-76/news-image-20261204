"""Draw one poster that sums up the world news of Friday 4 December 2026.

Everything is rendered from scratch with the Python standard library:
a hand-built 5x7 pixel font, a small raster canvas and a minimal PNG
encoder. No network, no randomness, no clock: the same bytes come out
of every run. The headlines are stored as data and were written for
this entry from the day's reporting.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024
MARGIN = 40
CONTENT = W - 2 * MARGIN

INK = (240, 242, 246)
PAPER = (9, 15, 31)
CARD = (18, 29, 54)
CARD_LINE = (50, 69, 105)
RED = (219, 52, 64)
AMBER = (246, 179, 49)
SKY = (99, 168, 252)
MINT = (54, 201, 152)
ROSE = (240, 128, 170)
PALE = (170, 184, 208)
DIM = (120, 136, 163)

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
KICKER = "ONE DAY OF WORLD NEWS, DRAWN AS ONE PICTURE"
MASTHEAD = "THE WORLD IN ONE DAY"

LEAD_TAG = "TOP STORY - RUSSIA"
LEAD_HEAD = "BLAST AT NUCLEAR RESEARCH CENTRE KILLS FIVE"
LEAD_BODY = (
    "A fire and explosion tore through the Sarov weapons research site in "
    "the Nizhny Novgorod region. Officials insist radiation levels stayed "
    "normal, no leak reached the public, and the cause is under inquiry."
)

STORIES = [
    ("EUROPE", SKY, "DEADLY STRIKES ROCK KYIV AS LONDON AND PARIS CALL MOSCOW'S LEAKED LEADERS' CALL A FAKE"),
    ("AMERICAS", MINT, "VENEZUELA'S GONZALEZ LANDS IN CARACAS, ENDING TWO YEARS OF EXILE"),
    ("CARIBBEAN", AMBER, "HAITIAN AND SALVADORAN FORCES BREACH A GANG STRONGHOLD NEAR THE CAPITAL"),
    ("CLIMATE", SKY, "UN WARNS THE STRONGEST EL NINO ON RECORD WILL LAST WELL INTO NEXT YEAR"),
    ("TECH", ROSE, "NVIDIA CHIEF JENSEN HUANG GRILLED BY US SENATORS OVER CHINA CHIP SALES"),
    ("HISTORY", AMBER, "AFTER 134 YEARS, FRANCE SENDS HOME SIX PEOPLE ONCE SHOWN IN A PARIS HUMAN ZOO"),
    ("MIDEAST", SKY, "EISENKOT EDGES TOWARD FORMING A NEW GOVERNMENT IN ISRAEL"),
    ("NORTH AMERICA", MINT, "CANADA ADMITS IT WILL MISS ITS CLIMATE TARGETS AND PIVOTS TO AN INVESTMENT PLAN"),
    ("MONEY", ROSE, "THE WORLD NOW COUNTS 3,000 BILLIONAIRES HOLDING NEARLY $20 TRILLION"),
    ("DIPLOMACY", AMBER, "EUROPEAN ENVOYS VOW A TOUGHER CLAMPDOWN ON RUSSIA'S SHADOW FLEET AT SEA"),
]

FOOTER = "EVERY STORY ABOVE BROKE OR WAS REPORTED ON 4 DECEMBER 2026"


class Canvas:
    """A flat RGB pixel buffer with rectangles and pixel-font text."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0, x1 = max(0, x), min(self.w, x + w)
        y0, y1 = max(0, y), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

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
                        self.rect(cx + col_i * scale, y + row_i * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    @staticmethod
    def text_width(s, scale):
        return max(0, len(s) * 6 * scale - scale)

    def wrap(self, s, scale, max_w):
        lines = []
        cur = ""
        for word in s.split():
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

    def globe(self, cx, cy, r, color):
        steps = 160
        for i in range(steps + 1):
            a = 2 * math.pi * i / steps
            self.rect(int(cx + r * math.cos(a)) - 1, int(cy + r * math.sin(a)) - 1,
                      3, 3, color)
        for frac in (-0.55, 0.0, 0.55):
            rx = r * math.sqrt(max(0.05, 1 - frac * frac))
            for i in range(steps + 1):
                a = 2 * math.pi * i / steps
                self.rect(int(cx + rx * math.cos(a) * 0.42) - 1,
                          int(cy + r * math.sin(a)) - 1, 3, 3, color)
            yy = int(cy + frac * r)
            self.rect(cx - int(rx), yy - 1, 2 * int(rx), 3, color)
        self.rect(cx - 1, cy - r, 3, 2 * r, color)


def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def render():
    cv = Canvas(W, H, PAPER)
    cv.rect(0, 0, W, 12, RED)
    cv.text(MARGIN, 34, KICKER, 3, DIM)
    cv.text(MARGIN, 68, MASTHEAD, 7, INK)
    cv.text(MARGIN, 132, DATE_LINE, 5, AMBER)
    cv.globe(W - MARGIN - 62, 108, 58, SKY)
    cv.rect(MARGIN, 182, CONTENT, 3, CARD_LINE)

    # Lead story.
    lead_y = 206
    lead_h = 246
    cv.rect(MARGIN, lead_y, CONTENT, lead_h, CARD)
    cv.frame(MARGIN, lead_y, CONTENT, lead_h, CARD_LINE, 2)
    cv.rect(MARGIN, lead_y, 10, lead_h, RED)
    cv.text(MARGIN + 36, lead_y + 22, LEAD_TAG, 3, RED)
    y = lead_y + 58
    for line in cv.wrap(LEAD_HEAD, 5, CONTENT - 72):
        cv.text(MARGIN + 36, y, line, 5, INK)
        y += 44
    y += 8
    for line in cv.wrap(LEAD_BODY, 3, CONTENT - 72):
        cv.text(MARGIN + 36, y, line, 3, PALE)
        y += 29

    # Story grid, two columns.
    grid_y = lead_y + lead_h + 22
    gap = 14
    card_w = (CONTENT - gap) // 2
    card_h = 84
    for idx, (tag, color, head) in enumerate(STORIES):
        col = idx % 2
        row = idx // 2
        x = MARGIN + col * (card_w + gap)
        yy = grid_y + row * (card_h + gap)
        cv.rect(x, yy, card_w, card_h, CARD)
        cv.rect(x, yy, 8, card_h, color)
        cv.text(x + 24, yy + 10, tag, 2, color)
        hy = yy + 30
        for line in cv.wrap(head, 2, card_w - 44)[:3]:
            cv.text(x + 24, hy, line, 2, INK)
            hy += 17

    foot_y = grid_y + 5 * (card_h + gap) + 4
    cv.rect(MARGIN, foot_y, CONTENT, 3, CARD_LINE)
    cv.text(MARGIN, foot_y + 14, FOOTER, 2, DIM)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    try:
        os.chmod(out_dir, 0o755)
    except OSError:
        pass
    blob = png_bytes(render())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(blob)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    print("wrote", path, len(blob), "bytes")


if __name__ == "__main__":
    main()
