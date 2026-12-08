"""Title screen (H1/T38.BIN pack, drawn by overlay P/HARA0.BIN): copyright lines in English + translator credit.

T38 item 14: 4-bit TIM 148x48 at VRAM (960,0), 3 rows of 16 px: "(c) 1994 ビックウエスト/マクロス製作委員会",
"(c) 2000 ビックウエスト", "Program (c) 2000 Shoeisha Co.,Ltd.". Item 15: "PUSH START button" 108x20 at (960,48).
HARA0 GsSPRITE records: copyright $98C8 (w 148, h 48, y 190, mx 74, my 24), PUSH START $98EC (v 48).
New: the same 148x48 TIM holds 4 rows of 12 px, the last "Translation by shadwolf-labs". Nothing else changes.
T38 must NOT grow: it loads at $80013000 and the memory from $80081000 is overwritten before its pictures are
copied out (file end $80080F08, 248 bytes spare). A 256x64 version (+4.6 KB) lost the flare animation at the end
of the file (white box on the pyramid, captures/titlecmp2.png).
Text drawn tall and squeezed to half width (this screen's pixels are twice as wide as tall).
"""
import os
import struct
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import subpic
from prologue import lum, text_alpha

LINES = ["© 1994 BIG WEST/Macross Production Committee",
         "© 2000 BIG WEST",
         "Program © 2000 Shoeisha Co.,Ltd.",
         "Translation by shadwolf-labs"]
W, H, ROW = 148, 48, 12
FONT, SIZE, BASE = "CabinCondensed-Bold.ttf", 13, 10    # baseline 10 px below each row top
COPY, PUSH = 14, 15
REC_COPY, REC_PUSH = 0x98C8, 0x98EC


ASC = 20   # baseline row inside line_alpha's image


def line_alpha(text):
    """One line, baseline at row ASC, cropped left/right only, squeezed to half width (2:1 pixels)."""
    fnt = subpic.font(FONT, SIZE)
    w = int(fnt.getlength(text)) + 6
    im = Image.new("L", (w, ASC + 10), 0)
    ImageDraw.Draw(im).text((2, ASC), text, fill=255, font=fnt, anchor="ls")
    box = im.getbbox()
    im = im.crop((box[0], 0, box[2], im.height))
    return im.resize((max(1, round(im.width * 0.5)), im.height), Image.LANCZOS)


def tim4(x, y, w, h, clut_bytes, pixels):
    """4-bit TIM with the given CLUT block (bytes after the flag word) and pixel rows of indices."""
    data = bytearray()
    for r in pixels:
        for k in range(0, w, 2):
            data.append(r[k] | r[k + 1] << 4)
    return struct.pack("<II", 0x10, 8) + clut_bytes + struct.pack("<I4H", 12 + len(data), x, y, w // 4, h) + bytes(data)


def build_t38():
    d = open(os.path.join(paths.DISCDIR, "H1", "T38.BIN"), "rb").read()
    n = struct.unpack_from("<I", d)[0]
    o = list(struct.unpack_from(f"<{n}I", d, 4)) + [len(d)]
    items = [d[o[i]:o[i + 1]] for i in range(n)]
    c = items[COPY]
    clen = struct.unpack_from("<I", c, 8)[0]
    # palette reordered so that blank = index 0 (blank video memory around the picture is 0, and something on the
    # title screen reads that area: with index 15 there it drew a white box over the pyramid, captures/titlecmp.png)
    old = list(struct.unpack_from("<16H", c, 20))       # 0 white, 1-14 grey ramp, 15 transparent
    new = [old[15]] + old[1:15] + [old[0]]               # 0 transparent, 1-14 ramp, 15 white
    clut = c[8:20] + struct.pack("<16H", *new) + c[20 + 32:8 + clen]
    pal = [lum(v) for v in new]
    pal[0] = -999                                        # never pick transparent for ink
    px = [[0] * W for _ in range(H)]
    for k, text in enumerate(LINES):
        im = line_alpha(text)
        if im.width > W - 2:
            raise ValueError(f"title line too wide ({im.width}): {text}")
        a = im.load()
        x0, y0 = (W - im.width) // 2, k * ROW + BASE - ASC
        for y in range(im.height):
            for x in range(im.width):
                v = a[x, y] / 255
                if v >= 0.15 and 0 <= y0 + y < H:
                    px[y0 + y][x0 + x] = min(range(1, 16), key=lambda i: abs(pal[i] - v * 248))
    items[COPY] = tim4(960, 0, W, H, clut, px)
    head = 4 + 4 * n
    head = (head + 3) & ~3
    offs, pos = [], o[0]                            # keep the original first offset (header padding)
    for it in items:
        offs.append(pos)
        pos += (len(it) + 3) & ~3
    out = bytearray(struct.pack("<I", n) + struct.pack(f"<{n}I", *offs))
    out += bytes(o[0] - len(out))
    for it in items:
        out += it + bytes(((len(it) + 3) & ~3) - len(it))
    assert len(out) == len(d), "title file must keep its size"
    return bytes(out)


def patch_hara0(raw=None):
    d = bytearray(raw or open(os.path.join(paths.DISCDIR, "P", "HARA0.BIN"), "rb").read())
    assert struct.unpack_from("<HH", d, REC_COPY + 8) == (148, 48) and d[REC_PUSH + 0xF] == 48
    struct.pack_into("<HH", d, REC_COPY + 8, W, H)
    struct.pack_into("<hh", d, REC_COPY + 0x18, W // 2, H // 2)
    struct.pack_into("<h", d, REC_COPY + 6, 190 + (H - 48) // 2)   # keep the top edge where it was
    d[REC_PUSH + 0xF] = 64
    return bytes(d)


def files():
    return {"H1/T38.BIN": build_t38()}


if __name__ == "__main__":
    t = build_t38()
    n = struct.unpack_from("<I", t)[0]
    o = struct.unpack_from(f"<{n}I", t, 4)
    tim = subpic.Tim(t[o[COPY]:o[COPY + 1]])
    pal = [lum(v) for v in struct.unpack_from("<16H", t, o[COPY] + 20)]
    im = Image.new("RGB", (W, H))
    im.putdata([(pal[tim.get(x, y)],) * 3 if tim.get(x, y) != 0 else (40, 0, 40) for y in range(H) for x in range(W)])
    im.resize((W * 4, H * 2), Image.NEAREST).save(os.path.join(paths.ROOT, "captures", "title_preview.png"))
    print("captures/title_preview.png", len(t) - os.path.getsize(os.path.join(paths.DISCDIR, "H1", "T38.BIN")), "bytes more")
