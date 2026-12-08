"""Boot screens in overlay P/HARA3.BIN: prologue crawl (English sheets + sprite records) and publisher card.

HARA3 holds two 4-bit text sheets (TIMs at $9090 -> VRAM x 512, $108D0 -> x 576; 256x240, rows 24 px) and 24
GsSPRITE records (36 bytes, $DD8..$1138) in screen order: u, v, w (+$E,$F,$8), tpage ($C), centre mx = w/2 ($18).
The game centres each record on screen by mx; records 6, 12, 22 are line endings put after 5, 11, 21 (negative mx).
English: script/en/prologue.tsv. Each line is drawn at double width and squeezed to half (the crawl's pixels are
twice as wide as tall), packed into the two sheets, and its record gets the new u, v, w, tpage, mx.
"""
import os
import struct
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import subpic

SHEETS = [(0x9090, 0x8), (0x108D0, 0x9)]      # TIM offset in HARA3, tpage value
SPRITES = 0xDD8
COUNT = 24
PIECES = (6, 12, 22)
FONT, SIZE = "DejaVuSans-Bold.ttf", 19


def lum(c):
    return ((c & 31) * 8 * 30 + (c >> 5 & 31) * 8 * 59 + (c >> 10 & 31) * 8 * 11) // 100


def draw(text, pal_lum):
    """Rows (24) of palette indices for one line, squeezed to half width; 15 = transparent."""
    fnt = subpic.font(FONT, SIZE)
    W = int(fnt.getlength(text)) + 8
    im = Image.new("L", (W, 24), 0)
    asc, desc = fnt.getmetrics()
    ImageDraw.Draw(im).text((3, (24 - asc - desc) // 2 + 1), text, fill=255, font=fnt)
    ol = im.filter(ImageFilter.MaxFilter(3))
    w = (W + 1) // 2
    im, ol = im.resize((w, 24), Image.LANCZOS), ol.resize((w, 24), Image.LANCZOS)
    a, o = im.load(), ol.load()
    rows = [[15] * w for _ in range(24)]
    for y in range(24):
        for x in range(w):
            t, e = a[x, y] / 255, o[x, y] / 255
            if max(t, e * 0.6) < 0.2:
                continue
            L = t * 248 + (1 - t) * 8
            rows[y][x] = min(range(15), key=lambda i: abs(pal_lum[i] - L))
    cols = [x for x in range(w) if any(rows[y][x] != 15 for y in range(24))]
    return [r[:cols[-1] + 2] for r in rows] if cols else [[15]] * 24


def load_en():
    out = {}
    for ln in open(os.path.join(paths.ROOT, "script", "en", "prologue.tsv"), encoding="utf8"):
        ln = ln.rstrip("\n")
        if ln and not ln.startswith("#"):
            k, _, text = ln.partition("\t")
            out[int(k)] = text
    return out


def build(raw=None):
    d = bytearray(raw or open(os.path.join(paths.DISCDIR, "P", "HARA3.BIN"), "rb").read())
    en = load_en()
    tims = []
    for off, tp in SHEETS:
        clen = struct.unpack_from("<I", d, off + 8)[0]
        blen = struct.unpack_from("<I", d, off + 8 + clen)[0]
        t = subpic.Tim(bytes(d[off:off + 8 + clen + blen]))
        for y in range(t.h):
            for x in range(t.w):
                t.set(x, y, 15)
        pal = struct.unpack_from("<16H", d, off + 20)
        tims.append((off, tp, t, [lum(c) for c in pal]))
    clut = [struct.unpack_from("<hh", d, SPRITES + 0x10), struct.unpack_from("<hh", d, SPRITES + 13 * 0x24 + 0x10)]
    free = [(s, r, 0) for s in range(2) for r in range(10)]   # (sheet, row, next free x)
    blank = None
    for k in range(COUNT):
        rec = SPRITES + k * 0x24
        text = en.get(k, "")
        if not text:
            assert k in PIECES, f"prologue line {k} is empty"
            blank = blank or rec
            struct.pack_into("<H", d, rec + 8, 2)          # 2 px of a transparent corner
            d[rec + 0xE], d[rec + 0xF] = 254, 216
            struct.pack_into("<h", d, rec + 0x18, 1)
            continue
        rows = draw(text, tims[0][3])
        w = len(rows[0])
        if w > 254:
            raise ValueError(f"prologue line {k} too wide ({w} px): {text}")
        i = next(i for i, (s, r, x) in enumerate(free) if x + w <= 254)   # first fit, keep a 2 px corner free
        s, r, x = free[i]
        free[i] = (s, r, x + w + 2)
        off, tp, t, _ = tims[s]
        for y in range(24):
            for xx in range(w):
                t.set(x + xx, r * 24 + y, rows[y][xx])
        struct.pack_into("<HHH", d, rec + 8, w, 24, tp)
        d[rec + 0xE], d[rec + 0xF] = x, r * 24
        struct.pack_into("<hh", d, rec + 0x10, *clut[s])     # palette of that sheet
        struct.pack_into("<h", d, rec + 0x18, w // 2)          # centre on screen
    for off, tp, t, _ in tims:
        b = t.bytes()
        d[off:off + len(b)] = b
    card(d)
    return bytes(d)


CARD = 0x11B8   # publisher card TIM 320x160 (white text on transparent index 15); the Takara katakana logo was at x 181-260, y 98-155


def text_alpha(text, size, font=FONT, squeeze=0.5):
    """Anti-aliased text, squeezed to `squeeze` width: this screen's pixels are twice as wide as tall."""
    fnt = subpic.font(font, size)
    W = int(fnt.getlength(text)) + 6
    asc, desc = fnt.getmetrics()
    im = Image.new("L", (W, asc + desc + 4), 0)
    ImageDraw.Draw(im).text((2, 2), text, fill=255, font=fnt)
    im = im.crop(im.getbbox())
    return im.resize((max(1, round(im.width * squeeze)), im.height), Image.LANCZOS)


def card(d):
    """Publisher card: 発売：株式会社 翔泳社 / 販売：株式会社 [Takara logo] ->
    'Published by  SHOEISHA' / 'Distributed by  TAKARA' (labels right-aligned at x 173, names from x 181)."""
    clen = struct.unpack_from("<I", d, CARD + 8)[0]
    blen = struct.unpack_from("<I", d, CARD + 8 + clen)[0]
    t = subpic.Tim(bytes(d[CARD:CARD + 8 + clen + blen]))
    pal = [lum(c) for c in struct.unpack_from("<16H", d, CARD + 20)]
    for y in range(t.h):
        for x in range(t.w):
            t.set(x, y, 15)

    def put(im, x0, ymid):
        a = im.load()
        y0 = ymid - im.height // 2
        assert x0 >= 0 and x0 + im.width <= t.w and y0 >= 0 and y0 + im.height <= t.h, "card text does not fit"
        for y in range(im.height):
            for x in range(im.width):
                v = a[x, y] / 255
                if v >= 0.15:
                    t.set(x0 + x, y0 + y, min(range(15), key=lambda i: abs(pal[i] - v * 248)))

    lab1, lab2 = text_alpha("Published by", 27), text_alpha("Distributed by", 27)
    put(lab1, 173 - lab1.width, 27)
    put(lab2, 173 - lab2.width, 128)
    name = text_alpha("SHOEISHA", 44)
    put(name, 181, 25)
    put(text_alpha("TAKARA", 44), 181, 128)        # the katakana Takara logo, replaced (user review 2026-12-07)
    b = t.bytes()
    d[CARD:CARD + len(b)] = b


def preview(path):
    d = build()
    out = Image.new("RGB", (640, 24 * 24 * 2), (20, 30, 60))
    for k in range(COUNT):
        rec = SPRITES + k * 0x24
        w, h, tp = struct.unpack_from("<HHH", d, rec + 8)
        u, v = d[rec + 0xE], d[rec + 0xF]
        off = SHEETS[0][0] if tp == 0x8 else SHEETS[1][0]
        clen = struct.unpack_from("<I", d, off + 8)[0]
        blen = struct.unpack_from("<I", d, off + 8 + clen)[0]
        t = subpic.Tim(d[off:off + 8 + clen + blen])
        pal = [lum(c) for c in struct.unpack_from("<16H", d, off + 20)]
        for y in range(h):
            for x in range(w):
                i = t.get(u + x, v + y)
                if i != 15:
                    for dx in (0, 1):
                        out.putpixel((320 + 2 * (x - struct.unpack_from("<h", d, rec + 0x18)[0]) + dx, k * 48 + y * 2), (pal[i],) * 3)
                        out.putpixel((320 + 2 * (x - struct.unpack_from("<h", d, rec + 0x18)[0]) + dx, k * 48 + y * 2 + 1), (pal[i],) * 3)
    out.save(path)
    clen = struct.unpack_from("<I", d, CARD + 8)[0]
    t = subpic.Tim(d[CARD:CARD + 8 + clen + struct.unpack_from("<I", d, CARD + 8 + clen)[0]])
    pal = [lum(c) for c in struct.unpack_from("<16H", d, CARD + 20)]
    im = Image.new("RGB", (t.w, t.h))
    im.putdata([(pal[t.get(x, y)],) * 3 if t.get(x, y) != 15 else (0, 0, 0) for y in range(t.h) for x in range(t.w)])
    im.resize((640, 320), Image.NEAREST).save(path.replace(".png", "_card.png"))


if __name__ == "__main__":
    preview(os.path.join(paths.ROOT, "captures", "prologue_preview.png"))
    print("captures/prologue_preview.png")
