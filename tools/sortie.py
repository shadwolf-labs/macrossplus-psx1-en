r"""Launch-scene subtitles (I\SORTIE*.BIN and their copies in H0/H1) in English.

  python tools/sortie.py NAME       build test_NAME with the English in script/en/sortie.json

Each sheet is a 4-bit TIM of 14-px rows, one subtitle line per row (tools/subpic.py redraws the rows).
"""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import subpic
from build_disc import build

COPIES = {"SORTIEG1": ["I/SORTIEG1.BIN", "H0/T28.BIN"]}


def translate(raw, rows):
    """raw = whole pack file (u32 count, offsets, TIMs); rows = {row: English} for its first TIM."""
    n = struct.unpack_from("<I", raw)[0]
    o = struct.unpack_from(f"<{n}I", raw, 4)
    end = o[1] if n > 1 else len(raw)
    tim = subpic.Tim(raw[o[0]:end])
    subpic.draw_rows(tim, {int(k): v for k, v in rows.items()})
    out = raw[:o[0]] + tim.bytes() + raw[end:]
    assert len(out) == len(raw)
    return out


def files():
    en = json.load(open(os.path.join(paths.ROOT, "script", "en", "sortie.json"), encoding="utf8"))
    out = {}
    for key, paths_ in COPIES.items():
        for p in paths_:
            raw = open(os.path.join(paths.DISCDIR, p), "rb").read()
            out[p] = translate(raw, en[key])
    return out


if __name__ == "__main__":
    print(build(sys.argv[1], files()))
