"""Build a test disc with the English text pictures.

  python -X utf8 tools/insert.py NAME          -> test_NAME/Macross_NAME.cue

English: script/en/*.tsv (FILE<TAB>TIM:ROW<TAB>English, see docs/translation_brief.md). The launch-scene copies
(H0/T28-29, H1/T30-35) take the English of the same Japanese line in I/SORTIE*.BIN. The Japanese of each row
comes from work/lines/lines_ja.json (tools/cutlines.py + transcription).
Story scenes: Cabin Condensed Bold 15, anti-aliased, left-aligned in 24-px rows (subpic.story_line).
Launch scenes: DejaVu Sans Bold 10, 1-bit with outline, centred in 14-px rows (subpic.draw_line).
"""
import glob
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import subpic
from build_disc import build

COPIES = ["H0/T28.BIN", "H0/T29.BIN"] + [f"H1/T{n}.BIN" for n in range(30, 36)]


def is_story(f):
    return f.startswith("H0/") and 4 <= int(f[4:6]) <= 27


def load_en():
    en = {}
    for p in sorted(glob.glob(os.path.join(paths.ROOT, "script", "en", "*.tsv"))):
        for ln in open(p, encoding="utf8"):
            ln = ln.rstrip("\n")
            if ln.strip() and not ln.startswith("#"):
                f, place, text = ln.split("\t", 2)
                en[(f, place)] = text
    return en


def japanese():
    """{(file, 'tim:row'): Japanese}"""
    L = json.load(open(os.path.join(paths.ROOT, "work", "lines", "lines_ja.json"), encoding="utf8"))
    out = {}
    for x in L:
        for p in x["places"]:
            f, t, r = p.rsplit(":", 2)
            out[(f, f"{t}:{r}")] = x["ja"]
    return out


def english_rows(log=print):
    """{file: {tim: {row: English}}} for every text picture that has English."""
    en, ja = load_en(), japanese()
    by_ja = {}
    for (f, place), text in en.items():
        if f.startswith("I/"):
            by_ja.setdefault(ja.get((f, place)), text)
    rows, missing = {}, 0
    for (f, place), j in ja.items():
        text = en.get((f, place))
        if text is None and f in COPIES:
            text = by_ja.get(j)
        if text is None:
            missing += 1
            continue
        t, r = map(int, place.split(":"))
        rows.setdefault(f, {}).setdefault(t, {})[r] = text
    log(f"{sum(len(r) for t in rows.values() for r in t.values())} rows in English, {missing} still Japanese")
    return rows


def translate_file(f, tims):
    raw = bytearray(open(os.path.join(paths.DISCDIR, f), "rb").read())
    n = struct.unpack_from("<I", raw)[0]
    o = list(struct.unpack_from(f"<{n}I", raw, 4)) + [len(raw)]
    story = subpic.font("CabinCondensed-Bold.ttf", 15)
    launch = subpic.font("DejaVuSans-Bold.ttf", 10)
    for t, rows in tims.items():
        tim = subpic.Tim(raw[o[t]:o[t + 1]])
        for r, text in rows.items():
            if is_story(f):
                subpic.story_line(tim, text, r * 24, story)
            else:
                subpic.draw_line(tim, text, r * 14, 14, launch)
        raw[o[t]:o[t + 1]] = tim.bytes()
    return bytes(raw)


def files(log=print):
    return {f: translate_file(f, tims) for f, tims in english_rows(log).items()}


if __name__ == "__main__":
    print(build(sys.argv[1], files(), log=lambda s: None))
