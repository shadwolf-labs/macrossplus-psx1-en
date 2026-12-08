"""Memory card messages in English (P/HARA5.BIN, the save/load overlay).

Three 4-bit sheets 256x240 (VRAM x 320 / 384 / 448), ten 24-px rows each, the same white anti-aliased palette as
the debrief text (index 15 = transparent). The overlay draws a message as a whole 256-wide row (sprite records at
$41BC..$4904, u/v/tpage set per message by msg2_proc), so each row is redrawn in place: same rows, same meaning.
Row 0:0 is the Yes / No choice; each word is centred where the Japanese word was (はい x 5-32, いいえ x 86-119).
English: script/en/cardmsg.tsv.
  python -X utf8 tools/cardmsg.py      -> captures/cardmsg_preview.png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import subpic

FILE = "P/HARA5.BIN"
SHEETS = [0x15D08, 0x1D548, 0x24D88]
FONT = ("CabinCondensed-Bold.ttf", 17)
YES_C, NO_C = 18, 102          # centres of はい / いいえ
TSV = os.path.join(paths.ROOT, "script", "en", "cardmsg.tsv")


def english():
    out = {}
    for ln in open(TSV, encoding="utf8"):
        ln = ln.rstrip("\n")
        if ln.strip() and not ln.startswith("#"):
            k, text = ln.split("\t", 1)
            s, r = map(int, k.split(":"))
            out[(s, r)] = text
    assert len(out) == 30, len(out)
    return out


def build():
    raw = bytearray(open(os.path.join(paths.DISCDIR, FILE), "rb").read())
    fnt = subpic.font(*FONT)
    tims = []
    for s, off in enumerate(SHEETS):
        size = 8 + 12 + 32 + 12 + 64 * 2 * 240        # flags, clut block (16 colours), pixel block
        tim = subpic.Tim(raw[off:off + size])
        assert (tim.x, tim.y, tim.w, tim.h) == (320 + 64 * s, 0, 256, 240)
        for r in range(10):
            text = english()[(s, r)]
            if "|" in text:
                yes, no = text.split("|")
                subpic.story_line(tim, no, r * 24, fnt, x0=NO_C - int(fnt.getlength(no)) // 2)
                keep = [[tim.get(x, y) for x in range(256)] for y in range(r * 24, r * 24 + 24)]
                subpic.story_line(tim, yes, r * 24, fnt, x0=YES_C - int(fnt.getlength(yes)) // 2)
                for dy, row in enumerate(keep):
                    for x, v in enumerate(row):
                        if v != 15:
                            tim.set(x, r * 24 + dy, v)
            else:
                used = subpic.story_line(tim, text, r * 24, fnt)
                assert used <= 250, (text, used)
        raw[off:off + size] = tim.bytes()
        tims.append(tim)
    return bytes(raw), tims


def files():
    return {FILE: build()[0]}


if __name__ == "__main__":
    from PIL import Image
    _, tims = build()
    im = Image.new("L", (256 * 3 + 16, 240), 40)
    for s, t in enumerate(tims):
        for y in range(240):
            for x in range(256):
                v = t.get(x, y)
                im.putpixel((s * 264 + x, y), 0 if v == 15 else (255 if v == 0 else 40 + v * 14))
    im = im.resize((im.width * 2, im.height * 2))
    p = os.path.join(paths.ROOT, "captures", "cardmsg_preview.png")
    im.save(p)
    print(p)
