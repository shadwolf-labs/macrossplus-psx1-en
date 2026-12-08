"""Cut the game's Japanese text pictures into lines (phase 2: script dump).

  python tools/cutlines.py            -> work/lines/lines.json + work/lines/read_NN.png (numbered lines to read)

Text sheets (4-bit TIMs inside the pack files):
  story scenes  H0/T04-T27         256 wide, rows of 24 px, palette index 15 = background (anti-aliased letters)
  launch scenes H0/T28-29, H1/T30-35, I/SORTIE*   rows of 14 px, index 2 = background
A line id is FILE:TIM:ROW (e.g. H0/T05.BIN:1:3). Identical lines (same pixels) are listed once, with all places.
"""
import collections
import hashlib
import json
import os
import struct
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

STORY = [f"H0/T{n:02d}.BIN" for n in range(4, 28)]
LAUNCH = ["H0/T28.BIN", "H0/T29.BIN"] + [f"H1/T{n}.BIN" for n in range(30, 36)] + \
         [f"I/SORTIE{c}{n}.BIN" for c in "GI" for n in range(1, 5)]
OUT = os.path.join(paths.ROOT, "work", "lines")


def sheets(path):
    """(tim index, width, height, palette rgb list, pixel getter) for each 4-bit TIM in a pack file."""
    d = open(os.path.join(paths.DISCDIR, path), "rb").read()
    n = struct.unpack_from("<I", d)[0]
    o = list(struct.unpack_from(f"<{n}I", d, 4)) + [len(d)]
    for i in range(n):
        t = d[o[i]:o[i + 1]]
        if t[:4] != b"\x10\0\0\0" or t[4] != 8:
            continue
        clut = struct.unpack_from("<16H", t, 20)
        q = 8 + struct.unpack_from("<I", t, 8)[0]
        _, x, y, w, h = struct.unpack_from("<I4H", t, q)
        px = t[q + 12:q + 12 + w * 2 * h]
        W = w * 4
        idx = [[(px[r * w * 2 + k // 2] >> (4 * (k & 1))) & 15 for k in range(W)] for r in range(h)]
        pal = [((c & 31) * 8, (c >> 5 & 31) * 8, (c >> 10 & 31) * 8) for c in clut]
        yield i, W, h, pal, idx


def cut():
    lines = collections.OrderedDict()   # pixel hash -> {places, image}
    for group, files, pitch in (("story", STORY, 24), ("launch", LAUNCH, 14)):
        for f in files:
            for ti, W, h, pal, idx in sheets(f):
                bg = collections.Counter(v for r in idx for v in r).most_common(1)[0][0]
                for row in range(h // pitch):
                    band = idx[row * pitch:(row + 1) * pitch]
                    cols = [x for x in range(W) if any(r[x] != bg for r in band)]
                    if not cols:
                        continue
                    key = hashlib.md5(bytes(v for r in band for v in r)).hexdigest()
                    place = f"{f}:{ti}:{row}"
                    if key not in lines:
                        im = Image.new("L", (cols[-1] + 2, pitch))
                        lum = [sum(c) // 3 for c in pal]
                        if group == "story":       # dark letters on light? normalise: ink = bright
                            lum = [255 - abs(l - lum[bg]) if False else abs(l - lum[bg]) for l in lum]
                        im.putdata([min(255, lum[v] * 255 // max(1, max(lum))) if v != bg else 0
                                    for r in band for v in r[:cols[-1] + 2]])
                        lines[key] = {"group": group, "places": [], "image": im}
                    lines[key]["places"].append(place)
    return list(lines.values())


def main():
    os.makedirs(OUT, exist_ok=True)
    lines = cut()
    out = []
    per = 30
    for s in range(0, len(lines), per):
        part = lines[s:s + per]
        H = sum(l["image"].height * 2 + 6 for l in part)
        sheet = Image.new("L", (560, H), 30)
        dr = ImageDraw.Draw(sheet)
        y = 0
        for k, l in enumerate(part):
            num = s + k
            dr.text((2, y + 4), f"{num:03d}", fill=160)
            im = l["image"].resize((l["image"].width * 2, l["image"].height * 2), Image.LANCZOS)
            sheet.paste(im, (40, y))
            y += im.height + 6
        sheet.save(os.path.join(OUT, f"read_{s // per:02d}.png"))
    for k, l in enumerate(lines):
        out.append({"n": k, "group": l["group"], "places": l["places"], "width": l["image"].width})
    json.dump(out, open(os.path.join(OUT, "lines.json"), "w"), indent=1)
    print(len(lines), "distinct lines,", sum(len(l["places"]) for l in lines), "places,",
          (len(lines) + per - 1) // per, "reading sheets")


if __name__ == "__main__":
    main()
