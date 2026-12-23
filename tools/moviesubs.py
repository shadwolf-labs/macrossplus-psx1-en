r"""Movie subtitles: English drawn in the black strip under the anime picture (P/MOVIE.BIN, NOTES.md "Movies").

The movie overlay MOVIE.BIN runs at $80050000 (reloaded from disc before every movie). It is Sony's sample STR
player: PlayStr($80050114, a0 = entry of the movie table $80052580, 36 bytes each: name, 24-bit, ?, last frame,
x 56, y 28, 320, 240, channel). Story clips (entries 0-15) are 24-bit pictures at (56, 28) in two frame buffers
(y 0 and 240); the strip under the picture stays black (the picture is moved up to y 12, see PICY). The graphics chip cannot draw on a 24-bit
screen, so the English is rendered by our code into 24-bit pixel lines (300 x 16, grey levels) and uploaded with
LoadImage into that strip of each frame buffer.

Hooks (static patches in MOVIE.BIN):
  $80050148 jal CdSearchFile -> jal MSTART (in the file tail, at the ring buffer $800537D0): copies the resident code + font and this
            movie's subtitle list to RES, then continues to CdSearchFile. Runs before the CD stream starts, so the
            tail (which lies in the stream ring buffer, $800537D0..) is still intact.
  $800507B8 lw v1,12(s1) -> jal FRAMEHOOK (strNext: v0 = frame number of the next frame, from the sector header,
            so the timing follows the movie itself at any CD speed). When the subtitle changes it renders it into
            the line set not in use and bumps GEN.
  $80050758 jal LoadImage -> jal SLICEHOOK (MDEC strip callback): uploads the strip as before; on the first strip
            of a frame, if that frame buffer has not got the current GEN yet, uploads the two lines too.
After loading an overlay the game zeroes its range from a table ($801E9D60, entry 5 = MOVIE: $80053760-$800D37E4);
that would wipe the tail, so the entry now starts at the end of the tail (the player's own variables
$80053760-$800537CF are shipped as zeros in the file instead).
Memory: the tops of the two VLC buffers ($800637D0 and $8008B7D0, 160 KB each, for full-screen movies; the 208x176
story clips use ~26 KB, the theoretical worst case 112 KB): line set A $80084650.., resident code/font/list +
line set B $800A8800..$800B37D0.

The opening (entry 16, M8, full-screen 320x240 at x 0) has no black strip: its English is laid over the picture as
it is shown (the movie data is untouched). FRAMEHOOK gives the letters a black outline (OUTLINE), and SLICEHOOK
copies the letters' pixels into each decoded 16-pixel strip just before it is uploaded (lines at y OVY.., 32 rows).
"First strip at x 0" (DECENV + $18) is how the code tells the opening from the story clips.

Subtitles: script/movies.json {"M0_a0": [[start, end, "English"], ...]} (seconds, 15 frames a second; key = file
M0-M8 + audio channel). "\n" in a text = line break; longer lines are wrapped at build time (max 2 lines).
"""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
from mipsasm import assemble

FILE = "P/MOVIE.BIN"
BASE = 0x80050000
TABLE = 0x80052580
DECENV = 0x80053790
RING = 0x800537D0                # stream ring buffer (32 sectors); $80053760-$800537CF = the player's variables
CDSEARCH, LOADIMAGE = 0x801D21E0, 0x801BC8D8
HOOKS = {0x80050148: (0x0C074878, "MSTART"), 0x800507B8: (0x8E23000C, "FRAMEHOOK"),
         0x80050758: (0x0C06F236, "SLICEHOOK")}
SETA = 0x80084650
RES = 0x800A8800
SETB = 0x800AC650
VLCTOP = 0x800B37D0
LW, LH = 300, 16                 # line: pixels, rows
LBYTES = LW * LH * 3             # 14,400
X0 = 10                          # screen x of the line
PICY = 12                        # story clips drawn at y 12 instead of 28 (table entries 0-15): the English then
                                 # ends at line 223, inside what a TV shows (at 28 it reached 236 and was cut off)
YS = (190, 207)                  # screen y of the two lines (picture now ends at 188)
OVY = 190                        # opening: screen y of the first of the two lines (32 rows, ends at 221)
FPS = 15
FONT = ("CabinCondensed-Bold.ttf", 17)
LEVELS = (0, 96, 176, 255)
# TEST ONLY (never in a release): MP_MOVIETEST=k makes the boot opening (entry 16) play story clip k with its
# subtitles, to check a clip without playing the story up to it.
TEST_OPENING = int(os.environ["MP_MOVIETEST"]) if os.environ.get("MP_MOVIETEST") else None
SUBS = os.environ.get("MP_MOVIESUBS") or os.path.join(paths.ROOT, "script", "movies.json")


def entries():
    """[(index, 'M0_a0')] for the story clips of the movie table."""
    d = open(os.path.join(paths.DISCDIR, FILE), "rb").read()
    out = []
    for k in range(17):
        e = struct.unpack_from("<9I", d, TABLE - BASE + k * 36)
        name = d[e[0] - BASE:e[0] - BASE + 16].split(b"\0")[0].decode()
        out.append((k, f"{name[4:6]}_a{e[8]}", e[3]))
    return out


def font():
    """95 glyphs (32-126): width word + 16 row words (2 bits a pixel, pixel p in bits 2p..2p+1)."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(os.path.join(paths.ROOT, "tools", "fonts", FONT[0]), FONT[1])
    asc, _ = f.getmetrics()
    top = f.getbbox("H")[1]
    out, widths = bytearray(), {}
    for c in range(32, 127):
        ch = chr(c)
        w = max(1, round(f.getlength(ch)))
        assert w <= 16, (ch, w)
        im = Image.new("L", (16, LH), 0)
        ImageDraw.Draw(im).text((0, 2 - top), ch, fill=255, font=f)
        px = im.load()
        rows = []
        for y in range(LH):
            v = 0
            for x in range(min(w + 1, 16)):
                q = min(3, (px[x, y] + 42) // 85)
                v |= q << (2 * x)
            rows.append(v)
        out += struct.pack("<17I", w, *rows)
        widths[ch] = w
    return bytes(out), widths


def wrap(text, widths):
    width = lambda s: sum(widths.get(c, 0) for c in s)
    lines = []
    for part in text.split("\n"):
        words, cur = part.split(" "), ""
        for wd in words:
            t = (cur + " " + wd).strip()
            if width(t) <= LW - 8 or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = wd
        lines.append(cur)
    for ln in lines:
        assert width(ln) <= LW - 4, f"line too wide: {ln}"
        assert all(32 <= ord(c) < 127 for c in ln), f"character not in the font: {ln}"
    assert len(lines) <= 2, f"more than 2 lines: {text}"
    return lines


def subtitle_lists(widths):
    subs = json.load(open(SUBS, encoding="utf8")) if os.path.exists(SUBS) else {}
    lists = {}
    test = TEST_OPENING
    for k, key, last in entries():
        if k == 16 and test is not None:          # TEST ONLY: the opening slot plays story clip `test`
            key = entries()[test][1]
        elif not subs.get(key):
            continue
        rows = []
        for s, e, text in subs[key]:
            if not text.strip():
                continue
            rows.append((round(float(s) * FPS), round(float(e) * FPS), "\n".join(wrap(text, widths))))
        rows.sort()
        lists[k] = rows
    return lists


ASM_RES = r"""
FRAMEHOOK:                  # v0 = frame number (loaded in our jal's delay slot), s1 = StrInfo; keep v0, a0
    nop
    addiu sp, sp, -48
    sw ra, 16(sp)
    sw a0, 20(sp)
    sw v0, 24(sp)
    sw s0, 28(sp)
    sw a1, 32(sp)
    sw a2, 36(sp)
    sw a3, 40(sp)
    la t0, LISTN
    lw t1, 0(t0)
    la t2, LIST
    addiu t3, zero, -1
    move t4, zero
FH_L:
    beq t4, t1, FH_F
    nop
    lhu t5, 0(t2)
    lhu t6, 2(t2)
    sltu t7, v0, t5
    bne t7, zero, FH_N
    nop
    sltu t7, v0, t6
    beq t7, zero, FH_N
    nop
    b FH_F
    move t3, t4
FH_N:
    addiu t4, t4, 1
    b FH_L
    addiu t2, t2, 8
FH_F:
    la t0, CURIDX
    lw t5, 0(t0)
    nop
    beq t5, t3, FH_RET
    nop
    sw t3, 0(t0)
    la t0, CURSET
    lw t6, 0(t0)
    li s0, SETA
    bne t6, s0, FH_SET
    nop
    li s0, SETB
FH_SET:
    move a0, s0
    move a1, zero
    bltz t3, FH_DRAW
    nop
    la t2, LIST
    sll t4, t3, 3
    addu t2, t2, t4
    lw a1, 4(t2)
FH_DRAW:
    jal RENDER
    nop
    li t0, DECENV
    lh t1, 0x18(t0)         # first strip at x 0 = the opening (text lies over the picture)
    nop
    bne t1, zero, FH_SHOW
    nop
    jal OUTLINE
    move a0, s0
FH_SHOW:
    la t0, CURSET
    sw s0, 0(t0)
    la t0, GEN
    lw t1, 0(t0)
    nop
    addiu t1, t1, 1
    sw t1, 0(t0)
FH_RET:
    lw ra, 16(sp)
    lw a0, 20(sp)
    lw v0, 24(sp)
    lw s0, 28(sp)
    lw a1, 32(sp)
    lw a2, 36(sp)
    lw a3, 40(sp)
    lw v1, 12(s1)           # what the hook replaced
    jr ra
    addiu sp, sp, 48

RENDER:                     # a0 = line set (2 lines of LBYTES), a1 = text (0 = none): clear, draw centred
    move t0, a0
    li t1, LBYTES2
RD_CLR:
    sw zero, 0(t0)
    addiu t1, t1, -4
    bne t1, zero, RD_CLR
    addiu t0, t0, 4
    beq a1, zero, RD_END
    nop
    move t9, a0             # line 0 buffer
    move t0, a1             # one line only? -> draw it on line 1
RD_SCAN:
    lbu t1, 0(t0)
    nop
    beq t1, zero, RD_ONE
    addiu t2, zero, 10
    beq t1, t2, RD_LINE
    nop
    b RD_SCAN
    addiu t0, t0, 1
RD_ONE:
    li t1, LBYTES
    addu t9, t9, t1
RD_LINE:                    # t9 = line buffer, a1 = text of this line (ends at 0 or 10)
    move t0, a1
    move t2, zero
RD_W:
    lbu t1, 0(t0)
    nop
    beq t1, zero, RD_W2
    addiu t3, zero, 10
    beq t1, t3, RD_W2
    addiu t1, t1, -32
    sltiu t3, t1, 95
    beq t3, zero, RD_W1
    sll t3, t1, 6
    sll t4, t1, 2
    addu t3, t3, t4         # *68
    la t4, FONT
    addu t3, t3, t4
    lw t3, 0(t3)
    nop
    addu t2, t2, t3
RD_W1:
    b RD_W
    addiu t0, t0, 1
RD_W2:
    addiu t3, zero, LW
    subu t3, t3, t2
    sra t3, t3, 1           # x of the first letter
    bgez t3, RD_X
    nop
    move t3, zero
RD_X:
    sll t4, t3, 1
    addu t4, t4, t3
    addu t8, t9, t4         # t8 = pixel of the pen (row 0)
RD_C:
    lbu t1, 0(a1)
    nop
    beq t1, zero, RD_END
    addiu t3, zero, 10
    beq t1, t3, RD_NL
    addiu t1, t1, -32
    sltiu t3, t1, 95
    beq t3, zero, RD_NEXT
    sll t3, t1, 6
    sll t4, t1, 2
    addu t3, t3, t4
    la t4, FONT
    addu t7, t3, t4         # glyph
    lw t6, 0(t7)            # width
    addiu t7, t7, 4
    move t5, t8             # row pointer
    addiu t0, zero, LH
RD_ROW:
    lw t1, 0(t7)            # 2-bit pixels
    move t2, t5
    move t3, t6
RD_PX:
    andi t4, t1, 3
    beq t4, zero, RD_PN
    nop
    la a2, LEVELS
    addu a2, a2, t4
    lbu a3, 0(a2)
    nop
    sb a3, 0(t2)
    sb a3, 1(t2)
    sb a3, 2(t2)
RD_PN:
    srl t1, t1, 2
    addiu t3, t3, -1
    bgtz t3, RD_PX
    addiu t2, t2, 3
    addiu t7, t7, 4
    addiu t5, t5, LW3
    addiu t0, t0, -1
    bgtz t0, RD_ROW
    nop
    sll t3, t6, 1
    addu t3, t3, t6
    addu t8, t8, t3         # pen += width * 3
RD_NEXT:
    b RD_C
    addiu a1, a1, 1
RD_NL:
    addiu a1, a1, 1
    li t1, LBYTES
    b RD_LINE
    addu t9, a0, t1
RD_END:
    jr ra
    nop

OUTLINE:                    # a0 = line set: black (value 1) around every letter pixel, both lines as one 32-row block
    li t0, OUTBYTES         # rows 1..30
    addiu a0, a0, LW3
    addu t0, a0, t0
OL_PX:
    lbu t1, 0(a0)
    nop
    sltiu t1, t1, 2
    bne t1, zero, OL_NEXT
    addiu t2, a0, NLW3
    addiu t3, zero, 3       # rows above, same, below
OL_ROW:
    addiu t4, zero, 3
    addiu t5, t2, -3
OL_COL:
    lbu t6, 0(t5)
    addiu t4, t4, -1
    bne t6, zero, OL_SKIP
    addiu t7, zero, 1
    sb t7, 0(t5)
    sb t7, 1(t5)
    sb t7, 2(t5)
OL_SKIP:
    bgtz t4, OL_COL
    addiu t5, t5, 3
    addiu t3, t3, -1
    bgtz t3, OL_ROW
    addiu t2, t2, LW3
OL_NEXT:
    addiu a0, a0, 3
    bne a0, t0, OL_PX
    nop
    jr ra
    nop

OVERLAY:                    # a0 = strip rect (x in 24-bit halfwords), a1 = its pixels: copy the letters into it
    lh t0, 0(a0)
    la t1, OVSET
    bne t0, zero, OV_GO
    nop
    la t2, CURIDX           # first strip of a frame: which text this whole frame gets
    lw t2, 0(t2)
    move t3, zero
    bltz t2, OV_LATCH
    nop
    la t3, CURSET
    lw t3, 0(t3)
    nop
OV_LATCH:
    sw t3, 0(t1)
OV_GO:
    lw t1, 0(t1)            # line set
    nop
    beq t1, zero, OV_END
    sll t0, t0, 1           # byte offset of the strip in a picture row (48 a strip)
    addiu t0, t0, NX0      # ... in a text row (starts at x X0)
    addiu t2, zero, 48      # bytes to do
    li t3, OVOFF
    addu t3, a1, t3         # strip row OVY
    bgez t0, OV_L
    nop
    addu t2, t2, t0         # left of the text: skip
    subu t3, t3, t0
    move t0, zero
OV_L:
    addiu t4, zero, LW3
    subu t4, t4, t0         # text bytes left in the row
    slt t5, t4, t2
    beq t5, zero, OV_R
    nop
    move t2, t4
OV_R:
    addu t1, t1, t0
    addiu t4, zero, 32
OV_ROW:
    move t5, t1
    move t6, t3
    addu t7, t1, t2
OV_PX:
    lbu t8, 0(t5)
    addiu t5, t5, 3
    beq t8, zero, OV_N
    nop
    sb t8, 0(t6)
    sb t8, 1(t6)
    sb t8, 2(t6)
OV_N:
    bne t5, t7, OV_PX
    addiu t6, t6, 3
    addiu t1, t1, LW3
    addiu t4, t4, -1
    bgtz t4, OV_ROW
    addiu t3, t3, 48
OV_END:
    jr ra
    nop

SLICEHOOK:                  # a0 = strip rect, a1 = pixels (MDEC callback)
    addiu sp, sp, -32
    sw ra, 16(sp)
    sw a0, 20(sp)
    sw s0, 24(sp)
    li t0, DECENV
    lh t1, 0x18(t0)
    nop
    bne t1, zero, SH_STORY
    nop
    jal OVERLAY             # the opening: letters into the strip, then upload it
    nop
    lw a0, 20(sp)
    lw ra, 16(sp)
    j LOADIMAGE
    addiu sp, sp, 32
SH_STORY:
    jal LOADIMAGE           # the strip, as before
    nop
    lw a0, 20(sp)
    nop
    lh t0, 0(a0)
    lh t1, 2(a0)
    li t2, DECENV
    lh t3, 0x18(t2)         # x of the first strip
    nop
    bne t0, t3, SH_RET
    slti t4, t1, 240
    xori t4, t4, 1          # frame buffer 0 / 1
    sll t4, t4, 2
    la t5, UPGEN
    addu t5, t5, t4
    la t6, GEN
    lw t6, 0(t6)
    lw t7, 0(t5)
    nop
    beq t6, t7, SH_RET
    nop
    la t8, CURSET
    lw s0, 0(t8)
    nop
    beq s0, zero, SH_RET
    sw t6, 0(t5)
    sll t4, t4, 2
    la t5, RECTS
    addu t5, t5, t4
    sw t5, 20(sp)
    move a0, t5
    jal LOADIMAGE
    move a1, s0
    lw a0, 20(sp)
    li a1, LBYTES
    addu a1, s0, a1
    jal LOADIMAGE
    addiu a0, a0, 8
SH_RET:
    lw ra, 16(sp)
    lw s0, 24(sp)
    jr ra
    addiu sp, sp, 32

    .align 4
CURIDX: .word -1
CURSET: .word 0
OVSET: .word 0
GEN: .word 0
UPGEN: .word 0, 0
LISTN: .word 0
LEVELS: .byte LV0, LV1, LV2, LV3
RECTS: .half RX, RY0, RW, LH, RX, RY1, RW, LH, RX, RY2, RW, LH, RX, RY3, RW, LH
    .align 4
FONT:
"""

ASM_TAIL = r"""
MSTART:                     # a0, a1 = CdSearchFile's; s2 = StrInfo of this movie
    addiu sp, sp, -32
    sw ra, 16(sp)
    sw a0, 20(sp)
    sw a1, 24(sp)
    la t0, RESIMG
    li t1, RES
    li t2, RESLEN
MS_CP:
    lw t3, 0(t0)
    addiu t0, t0, 4
    sw t3, 0(t1)
    addiu t2, t2, -4
    bgtz t2, MS_CP
    addiu t1, t1, 4
    la t0, S00IMG           # the menu callouts' subtitle block (voicesubs.py, S00)
    li t1, S00BLK
    li t2, S00LEN
MS_CP2:
    lw t3, 0(t0)
    addiu t0, t0, 4
    sw t3, 0(t1)
    addiu t2, t2, -4
    bgtz t2, MS_CP2
    addiu t1, t1, 4
    la t0, CLIPS            # {StrInfo, count, list size, list} per subtitled movie, ends with 0
MS_FIND:
    lw t1, 0(t0)
    nop
    beq t1, zero, MS_FLUSH
    nop
    beq t1, s2, MS_HIT
    nop
    lw t2, 8(t0)
    addiu t0, t0, 12
    b MS_FIND
    addu t0, t0, t2
MS_HIT:
    lw t2, 4(t0)
    li t3, LISTN
    sw t2, 0(t3)
    lw t2, 8(t0)
    addiu t0, t0, 12
    li t1, LIST
MS_CPL:
    lw t3, 0(t0)
    addiu t0, t0, 4
    sw t3, 0(t1)
    addiu t2, t2, -4
    bgtz t2, MS_CPL
    addiu t1, t1, 4
MS_FLUSH:
    addiu t2, zero, 0xA0    # BIOS FlushCache: the copied code is new to the instruction cache
    jalr t2
    addiu t1, zero, 0x44
    lw ra, 16(sp)
    lw a0, 20(sp)
    lw a1, 24(sp)
    j CDSEARCH
    addiu sp, sp, 32
    .align 4
"""


def consts():
    return {"SETA": SETA, "SETB": SETB, "RES": RES, "DECENV": DECENV, "LOADIMAGE": LOADIMAGE, "CDSEARCH": CDSEARCH,
            "LBYTES": LBYTES, "LBYTES2": 2 * LBYTES, "LW": LW, "LH": LH, "LW3": LW * 3, "NLW3": -LW * 3,
            "OUTBYTES": 30 * LW * 3, "NX0": -X0 * 3, "OVOFF": OVY * 48,
            "LV0": LEVELS[0], "LV1": LEVELS[1], "LV2": LEVELS[2], "LV3": LEVELS[3],
            "RX": X0 * 3 // 2, "RW": LW * 3 // 2, "RY0": YS[0], "RY1": YS[1], "RY2": YS[0] + 240, "RY3": YS[1] + 240}


def build(log=print):
    raw = bytearray(open(os.path.join(paths.DISCDIR, FILE), "rb").read())
    assert len(raw) == 0x3760
    fnt, widths = font()
    lists = subtitle_lists(widths)
    c = consts()
    # resident image: code, variables, font; then LIST (this movie's list, copied by MSTART)
    code, sym = assemble(ASM_RES, RES, dict(c, LIST=0))      # first pass for sizes
    font_at = sym["FONT"]
    list_at = (font_at + len(fnt) + 15) & ~15
    code, sym = assemble(ASM_RES, RES, dict(c, LIST=list_at))
    assert RES + len(code) == font_at
    img = code + fnt
    img += bytes((-len(img)) % 4)
    # subtitle lists, absolute text pointers for their place at LIST
    clips = bytearray()
    biggest = 0
    for k, rows in sorted(lists.items()):
        head = bytearray()
        texts = bytearray()
        for s, e, t in rows:
            head += struct.pack("<HHI", s, e, list_at + 8 * len(rows) + len(texts))
            texts += t.encode("ascii") + b"\0"
        body = head + texts
        body += bytes((-len(body)) % 4)
        biggest = max(biggest, len(body))
        clips += struct.pack("<III", TABLE + 36 * k, len(rows), len(body)) + body
    clips += bytes(4)
    end = list_at + biggest
    import voicesubs
    s00at, s00 = voicesubs.s00_block()
    assert end <= s00at, f"resident area too small: {end - RES} + {len(s00)} bytes"
    tail_at = RING                      # the player's variables lie between the file end and the ring buffer
    raw += bytes(RING - BASE - len(raw))
    tc = dict(c, RESIMG=0, RESLEN=len(img), CLIPS=0, LIST=list_at, LISTN=sym["LISTN"], S00IMG=0, S00BLK=s00at,
              S00LEN=len(s00))
    tcode, _ = assemble(ASM_TAIL, tail_at, tc)
    tc.update(RESIMG=tail_at + len(tcode), S00IMG=tail_at + len(tcode) + len(img),
              CLIPS=tail_at + len(tcode) + len(img) + len(s00))
    tcode, _ = assemble(ASM_TAIL, tail_at, tc)
    tail = tcode + img + s00 + clips
    for a, (old, lab) in HOOKS.items():
        o = a - BASE
        assert struct.unpack_from("<I", raw, o)[0] == old, hex(a)
        target = tail_at if lab == "MSTART" else sym[lab]
        struct.pack_into("<I", raw, o, 0x0C000000 | (target >> 2) & 0x3FFFFFF)
    out = bytes(raw) + tail
    out += bytes((-len(out)) % 4)
    global TAIL_END
    TAIL_END = BASE + len(out)
    log(f"movie subtitles: {len(lists)} movies, {sum(len(r) for r in lists.values())} lines; MOVIE.BIN "
        f"14176 -> {len(out)} bytes; resident {end - RES} + S00 block {len(s00)} of {SETB - RES} bytes")
    assert tail_at + len(tail) < 0x800637D0
    return out


CLEARTAB = 0x801E9D60 + 5 * 8   # the game zeroes {start, words} of each overlay after loading it; MOVIE.BIN's
BSS_END = 0x800D37E4             # range $80053760-$800D37E4 would wipe our tail: it now starts after the tail


def files(log=print):
    mv = build(log)
    exe = bytearray(open(os.path.join(paths.DISCDIR, "SLPS_027.91"), "rb").read())
    o = CLEARTAB - 0x801B6800
    assert struct.unpack_from("<II", exe, o) == (0x80053760, (BSS_END - 0x80053760) // 4)
    struct.pack_into("<II", exe, o, TAIL_END, (BSS_END - TAIL_END) // 4)
    mv = bytearray(mv)
    for k in range(16):                         # story clips: picture higher, room for the English below it
        q = TABLE - BASE + k * 36 + 5 * 4
        assert struct.unpack_from("<II", mv, q - 4) == (56, 28), k
        struct.pack_into("<I", mv, q, PICY)
    for a, y in ((0x800502E8, 188), (0x80050304, 428)):   # MACROSS PLUS logo (LoadImage x 252, y, 150 x 11) under
        q = a - BASE                                        # the picture, in both frame buffers: up by as much
        assert struct.unpack_from("<I", mv, q)[0] == 0x24060000 | y, hex(a)
        struct.pack_into("<I", mv, q, 0x24060000 | (y - (28 - PICY)))
    if TEST_OPENING is not None:
        mv = bytearray(mv)
        o = TABLE - BASE
        mv[o + 16 * 36:o + 17 * 36] = mv[o + TEST_OPENING * 36:o + (TEST_OPENING + 1) * 36]
        mv = bytes(mv)
        log(f"TEST: opening plays entry {TEST_OPENING}")
    return {FILE: bytes(mv), "SLPS_027.91": bytes(exe)}


if __name__ == "__main__":
    for k, key, last in entries():
        print(k, key, last, f"{last / FPS:.1f}s")
    build()
