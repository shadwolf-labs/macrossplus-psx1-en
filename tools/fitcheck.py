"""Check translated lines: every Japanese line has English, and each English line fits its picture row.

  python -X utf8 tools/fitcheck.py script/en/story.tsv [more.tsv ...]

TSV format (UTF-8): FILE<TAB>TIM:ROW<TAB>English   (lines starting with # are comments)
Story scenes (H0/T04-T27): Cabin Condensed Bold 15, up to 195 px (about 32 letters). Launch scenes: DejaVu Sans Bold 10, up to 250 px
(the outline adds 2 px). Allowed characters: A-Z a-z 0-9 space . , ' " ! ? - : ; ( ) % & / ... (three dots).
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import subpic
from insert import COPIES

MAXW = 250          # launch rows (centred under the picture)
MAXW_STORY = 195    # debrief rows: the dialogue box shows x 100-300 of the screen (captures/j05/zoom2.png)
ALLOWED = re.compile(r"^[A-Za-z0-9 .,'\"!?\-:;()%&/]*$")


def font_for(f):
    return subpic.font("CabinCondensed-Bold.ttf", 15) if f.startswith("H0/T0") or f.startswith("H0/T1") or \
        f.startswith("H0/T2") and int(f[4:6]) < 28 else subpic.font("DejaVuSans-Bold.ttf", 10)


def is_story(f):
    return f.startswith("H0/") and 4 <= int(f[4:6]) <= 27


def load(paths_):
    en = {}
    for p in paths_:
        for ln in open(p, encoding="utf8"):
            ln = ln.rstrip("\n")
            if not ln.strip() or ln.startswith("#"):
                continue
            f, place, text = ln.split("\t", 2)
            en[(f, place)] = text
    return en


def main():
    en = load(sys.argv[1:])
    L = json.load(open(os.path.join(paths.ROOT, "work", "lines", "lines_ja.json"), encoding="utf8"))
    files = {k[0] for k in en}
    wanted = {}
    for x in L:
        for p in x["places"]:
            f, t, r = p.rsplit(":", 2)
            if f in files:
                wanted[(f, f"{t}:{r}")] = x["ja"]
    problems = 0
    story = subpic.font("CabinCondensed-Bold.ttf", 15)
    launch = subpic.font("DejaVuSans-Bold.ttf", 10)
    for k, ja in sorted(wanted.items()):
        if k not in en and k[0] not in COPIES:   # copies take the English of I/SORTIE* (tools/insert.py)
            print("MISSING", *k, ja)
            problems += 1
    for k, text in sorted(en.items()):
        if k not in wanted:
            print("NO SUCH LINE", *k, text)
            problems += 1
            continue
        fnt = story if is_story(k[0]) else launch
        w = fnt.getlength(text) + (2 if not is_story(k[0]) else 1)
        lim = MAXW_STORY if is_story(k[0]) else MAXW
        if w > lim:
            print(f"TOO WIDE ({w:.0f} px > {lim})", *k, text)
            problems += 1
        if not ALLOWED.match(text.replace("...", "")):
            print("BAD CHARACTER", *k, text)
            problems += 1
    print(f"{len(en)} lines checked, {problems} problems")


if __name__ == "__main__":
    main()
