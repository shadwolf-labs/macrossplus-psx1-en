"""Write script/Macross_script.xlsx (not in git: holds the game's Japanese text).
  python -X utf8 tools/export_script.py          (needs openpyxl)

Sheets:
- Debriefs: the post-mission scenes (H0/T04-T27): file, picture:row, Japanese, English.
- Launch: the hangar launch scenes (I/SORTIE*; their copies in H0/T28-29, H1/T30-35 use the same English).
- Movies: speech in the 16 anime clips (M0-M7, two clips each), Whisper draft (to check by ear), English.
- Voices: spoken sound-bank samples (S00 callouts, S07-S19 mission voices; S20 = S07), Japanese, English.
"""
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
from insert import load_en, japanese, is_story
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

OUT = os.path.join(paths.ROOT, "script", "Macross_script.xlsx")


def sheet(wb, title, head, widths):
    ws = wb.create_sheet(title)
    ws.append(head)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="DDDDDD")
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w
    ws.freeze_panes = "A2"
    return ws


def srt(path):
    out = []
    blocks = open(path, encoding="utf8").read().strip().split("\n\n")
    for b in blocks:
        ln = b.splitlines()
        if len(ln) >= 3 and "-->" in ln[1]:
            out.append((ln[1].split(" --> ")[0][:8], " ".join(ln[2:])))
    return out


def main():
    en, ja = load_en(), japanese()
    wb = Workbook()
    wb.remove(wb.active)
    key = lambda k: (k[0], [int(v) for v in k[1].split(":")])
    ws = sheet(wb, "Debriefs", ["File", "Picture:row", "Japanese", "English"], [14, 12, 50, 55])
    for k in sorted((k for k in ja if is_story(k[0])), key=key):
        ws.append([k[0], k[1], ja[k], en.get(k, "")])
    ws = sheet(wb, "Launch", ["File", "Picture:row", "Japanese", "English"], [16, 12, 50, 55])
    for k in sorted((k for k in ja if k[0].startswith("I/")), key=key):
        ws.append([k[0], k[1], ja[k], en.get(k, "")])
    ws = sheet(wb, "Movies", ["Clip", "Time", "Japanese (Whisper draft, to check)", "English"], [12, 10, 60, 55])
    for p in sorted(glob.glob(os.path.join(paths.ROOT, "work", "audio", "M?_a?.srt"))):
        clip = os.path.basename(p)[:-4]
        for t, text in srt(p):
            ws.append([clip, t, text, ""])
    ws = sheet(wb, "Mission voices", ["Sample", "Japanese (Whisper draft, to check)", "English"], [12, 60, 55])
    sp = os.path.join(paths.ROOT, "work", "audio", "vab", "speech.txt")
    if os.path.exists(sp):
        for ln in open(sp, encoding="utf8"):
            s, text = ln.rstrip("\n").split(": ", 1)
            ws.append([s, text.strip("|").replace("|", " / "), ""])
    for w in wb.worksheets:
        for row in w.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
