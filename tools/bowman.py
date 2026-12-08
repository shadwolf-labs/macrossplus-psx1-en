"""GULD GOA BOMAN -> GULD GOA BOWMAN on the pilot spec sheet (H0/T00.BIN, 4-bit TIM at $5B228, 256x146,
VRAM 768,0; name at x 7-80, y 127-141). The font has no W: W = the sheet's own M turned upside down. The
name is drawn on the Story mode GULD PLAY screen (sprite u 0-89, v 124-145, seen in RAM) but the screen edge
cuts it at x 83, so 5 letters lose one of their two identical stroke columns to fit x 7-82.
Palette: 0 white, 1-14 grey ramp (dark -> light), 15 transparent.

  python tools/bowman.py      -> writes captures/bowman.png (before / after, 6x)
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import subpic

FILE, OFF = "H0/T00.BIN", 0x5B228
Y0, Y1 = 127, 142             # rows of the name (Y1 exclusive); row 141 = soft bottom edge
X0, X1 = 7, 81                # GULD GOA BOMAN
O_END, M0, M1 = 60, 60, 67    # B O | M (cols 60-66) | A N
NEW_X1 = 83                   # visible part of the name ends at x 82 (screen edge on GULD PLAY)


def levels(tim):
    """brightness 0-31 of palette index i (15 = transparent = 0)."""
    pal = struct.unpack_from("<16H", tim.data, 20)
    return [0 if i == 15 else pal[i] & 31 for i in range(16)]


def patched(raw):
    tim = subpic.Tim(raw[OFF:OFF + 8 + 32 + 12 + 256 * 146 // 2 + 12])
    lv = levels(tim)
    g = lambda x, y: lv[tim.get(x, y)]
    cols = [[g(x, y) for y in range(Y0, Y1)] for x in range(X0, X1)]
    m = [[g(x, y) for y in range(Y0, Y1)] for x in range(M0, M1)]
    # W = M flipped vertically (glyph body rows 128-140 = list index 1..13; keep row 127 and the bottom edge row)
    w = [[c[0]] + c[1:14][::-1] + c[14:] for c in m]
    new = cols[:O_END - X0] + w + cols[O_END - X0:]
    # make room by thinning 2-px strokes: drop one of two identical neighbouring columns in a few letters
    # (spaces and the glyph shapes stay as they are; at most one column per letter)
    drop = len(new) - (NEW_X1 - X0)
    diff = lambda j: sum(abs(a - b) for a, b in zip(new[j], new[j + 1]))
    cand = sorted((j for j in range(len(new) - 1) if sum(new[j]) > 150), key=diff)
    gone = []
    for j in cand:
        if len(gone) == drop:
            break
        if all(abs(j - k) >= 6 for k in gone):
            gone.append(j)
    assert len(gone) == drop, gone
    out = [c for j, c in enumerate(new) if j not in gone]
    # back to palette: nearest level, 0 -> transparent
    back = {v: i for i, v in reversed(list(enumerate(lv)))}
    back[0] = 15
    idx = lambda v: back[v]
    assert all(tim.get(x, y) == 15 for x in range(X1, 97) for y in range(Y0 - 3, 146))
    for x in range(X0, NEW_X1):
        for r in range(Y1 - Y0):
            tim.set(x, Y0 + r, idx(out[x - X0][r]))
    out_raw = bytearray(raw)
    out_raw[OFF:OFF + len(tim.data)] = tim.data
    return bytes(out_raw), tim


def files():
    raw = open(os.path.join(paths.DISCDIR, FILE), "rb").read()
    return {FILE: patched(raw)[0]}


if __name__ == "__main__":
    from PIL import Image
    raw = open(os.path.join(paths.DISCDIR, FILE), "rb").read()
    old = subpic.Tim(raw[OFF:OFF + 20000])
    _, new = patched(raw)
    lv = levels(old)
    im = Image.new("L", (100, 2 * 18), 40)
    for t, dy in ((old, 0), (new, 18)):
        for y in range(Y0 - 1, Y1 + 1):
            for x in range(0, 100):
                i = t.get(x, y)
                im.putpixel((x, dy + y - Y0 + 1), 40 if i == 15 else lv[i] * 8)
    im.resize((600, 216), Image.NEAREST).save(os.path.join(paths.ROOT, "captures", "bowman.png"))
