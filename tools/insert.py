"""Build a test disc with the English text pictures.

  python -X utf8 tools/insert.py NAME                 -> test_NAME/Macross_NAME.cue
  python -X utf8 tools/insert.py NAME --debrief 5      -> TEST ONLY jump disc: every mission is skipped and the
      debrief scene H0/T05 follows each launch (4-15 Guld, 16-27 Isamu). Never release a jump disc.
  python -X utf8 tools/insert.py NAME --ending           -> TEST ONLY: the ending (staff roll) after the first stage movie.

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
        if os.path.basename(p).startswith(("prologue", "cardmsg", "voices", "movies")):   # own tools
            continue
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
    import prologue
    out = {f: translate_file(f, tims) for f, tims in english_rows(log).items()}
    out["P/HARA3.BIN"] = prologue.build()          # boot: publisher card + prologue crawl
    import title
    out.update(title.files())                       # title screen: copyright lines + translator credit
    import cardmsg
    out.update(cardmsg.files())                     # memory card messages
    import moviesubs
    out.update(moviesubs.files(log))                # movie subtitles (script/movies.json)
    import voicesubs
    out.update(voicesubs.files(log, out.get("SLPS_027.91")))   # mission voice subtitles (script/en/voices.tsv)
    import bowman
    raw = out.get(bowman.FILE)
    out[bowman.FILE] = bowman.patched(raw)[0] if raw else bowman.files()[bowman.FILE]   # BOMAN -> BOWMAN
    import endcredits
    out.update(endcredits.files(log, out.get("SLPS_027.91")))               # staff roll captions
    return out


def patch(raw, off, old, new):
    assert struct.unpack_from("<I", raw, off)[0] == old, hex(off)
    struct.pack_into("<I", raw, off, new)


def debrief_jump(out, k):
    """Test only. Main loop ($801B8684 jal run-mission -> nop): the story goes straight from the stage movie to
    the debrief (mode 4, overlay HARA1). HARA1 loads H0/T(0x104 + n) for Guld, T(0x110 + n) for Isamu, with
    n = byte $801F3B34 and pilot = byte $801F3AC8 (copied from $801F3B35 at HARA1's start): all three reads
    become constants."""
    assert 4 <= k <= 27
    pilot, n = (0, k - 4) if k < 16 else (1, k - 16)
    exe = bytearray(out.get("SLPS_027.91") or open(os.path.join(paths.DISCDIR, "SLPS_027.91"), "rb").read())
    patch(exe, 0x801B8684 - 0x801B6800, 0x0C06E2AA, 0)
    h1 = bytearray(out.get("P/HARA1.BIN") or open(os.path.join(paths.DISCDIR, "P/HARA1.BIN"), "rb").read())
    patch(h1, 0x208, 0x90423B34, 0x24020000 | n)   # lbu v0,$3B34(v0) -> addiu v0,zero,n
    patch(h1, 0x230, 0x90423AC8, 0x24020000 | pilot)   # lbu v0,$3AC8(v0) -> addiu v0,zero,pilot
    # HARA1 starts by copying the pilot from $801F3B35 to $801F3AC8: make that the constant too, else the
    # scene's script and voices stay Guld's while the text is Isamu's (wrong voices, rows past the picture)
    patch(h1, 0xF4, 0x90423B35, 0x24020000 | pilot)    # lbu v0,$3B35(v0) -> addiu v0,zero,pilot
    out["SLPS_027.91"], out["P/HARA1.BIN"] = bytes(exe), bytes(h1)


def ending_jump(out):
    """Test only. Main loop: instead of the first mission ($801B8684 jal run-mission) run the ending overlay
    HARA2 ($40C, loaded to $8012A000 by $801B8A60) right after the first stage movie."""
    exe = bytearray(out.get("SLPS_027.91") or open(os.path.join(paths.DISCDIR, "SLPS_027.91"), "rb").read())
    o = 0x801B867C - 0x801B6800
    assert struct.unpack_from("<4I", exe, o) == (0x3C01801F, 0xA0223AA8, 0x0C06E2AA, 0)
    struct.pack_into("<4I", exe, o, 0x3C058012, 0x34A5A000, 0x0C000000 | (0x801B8A60 >> 2) & 0x3FFFFFF, 0x2404040C)
    out["SLPS_027.91"] = bytes(exe)


if __name__ == "__main__":
    out = files()
    if "--debrief" in sys.argv:
        debrief_jump(out, int(sys.argv[sys.argv.index("--debrief") + 1]))
    if "--ending" in sys.argv:
        ending_jump(out)
    print(build(sys.argv[1], out, log=lambda s: None))
