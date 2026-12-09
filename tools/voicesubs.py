r"""Subtitles for the spoken samples of the stage sound banks (mission voices, S\S07-S20; script/en/voices.tsv).

How the game plays them (NOTES.md "Mission voices"): each exchange is a tiny SEQ (program k, notes 60/62/64 =
tones 0/1/2) of the stage's VAB; every note ends in the sound library's voice key-on $801DEBA0, with the current
bank id at $801FEA19 and the sample (VAG) number at $801FEA2E (libsnd _svm_cur). VAB header of bank id n: word
$801FE970[n].

Where our code lives:
- Resident stub (always loaded): three pieces of the graphics library's debug messages, printed only at debug
  level >= 2 (the game keeps level 0, byte $801EBDD6): VARS $801B73A0 ("ResetGraph(%d)..."), VON $801B73E0
  ("SetGrapQue".."DrawSync(%d)..."), SUBDRAW $801B7498 ("ClearOTag".."PutDispEnv(%08x)...").
- Per stage: a block (code, font, text, picture buffer) placed in the stage's own sound bank file right after the
  VAB header, before the sample body. The game keeps a bank's file in memory up to the body (the next file is
  loaded at file start + body offset), so the block stays resident exactly while that stage's voices can play;
  the body offset grows by the block's size. Its code works at any address (base register, pc-relative calls).

Hooks:
  $801DDDEC, $801DCA24  jal $801DEBA0 -> jal VON: bank header -> block after it (magic); if found, the block notes
                        the sample's line, its length and the start time (VSync counter $801F2E94) and remembers
                        itself in VARS (CURBLK). Runs in the sound interrupt: t-registers only.
  $801C2558/$801C255C   GsDrawOt: `lw a0,16(a0); jal DrawOTag` -> `jal SUBDRAW; nop`: a0 = the GsOT. SUBDRAW undoes
                        the last change if it is in this list, then (CURBLK with magic) runs the block's DRAW: while a line
                        is due, draws it (once) into a 4-bit 256x22 picture, sends it to video memory (960,432),
                        palette (960,464), and inserts a sprite right after the list's own last entry org[0]
                        (not after its closing packet: libgs shares and moves that one, GsSortOt); then DrawOTag(ot->tag) as before.
Shown from the key-on for the sample's length + 0.4 s (at least 1.25 s), or until the next line of that bank.
"""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import smallfont
from mipsasm import assemble

MAGIC = 0x4253504D            # "MPSB"
VARS, VON, SUBDRAW = 0x801B73A0, 0x801B73E0, 0x801B7498
VON_ROOM, SUBDRAW_ROOM = 0x801B7438 - VON, 0x801B7528 - SUBDRAW
KEYON = 0x801DEBA0
HOOKS_KEYON = (0x801DDDEC, 0x801DCA24)
GSDRAWOT_LW = 0x801C2558      # lw a0,16(a0) ; next word: jal DrawOTag
DRAWOTAG, LOADIMAGE, VSYNC = 0x801BCC20, 0x801BC8D8, 0x801F2E94
DRAWENV = 0x801EBDE4          # libgpu's copy of the last PutDrawEnv (clip RECT, offset x, y)
TVX, TVY, TCX, TCY = 960, 432, 960, 464   # free in every video memory snapshot (NOTES.md)
TW, TH = 256, 22              # picture: 2 lines of the small font with outline
SX, SY = 32, 166              # on screen (320 x 240, from the clip corner): centred, above the weapon list and armour bars
WRAP = 246
HOLD, MINF = 24, 75           # frames after the sample / at least

STUB_VON = r"""
VON:                        # in the sound interrupt: t0-t5 only (a0, a1 are the key-on's arguments)
    lui t0, 0x8020
    lbu t1, -0x15e7(t0)     # bank id
    nop
    sll t1, t1, 2
    addu t1, t1, t0
    lw t1, -0x1690(t1)      # its VAB header
    nop
    lhu t2, 18(t1)          # programs
    nop
    sll t2, t2, 9
    addu t1, t1, t2
    addiu t1, t1, 0xa20     # header = 32 + 2048 + 512 * programs + 512
    lw t3, 0(t1)
    lui t4, MAGHI
    ori t4, t4, MAGLO
    bne t3, t4, VON_GO
    addiu t5, t1, 12
    jr t5                   # block + 12 (t1 = block)
    nop
VON_GO:
    j KEYON
    nop
"""

STUB_DRAW = r"""
SUBDRAW:                    # a0 = GsOT (replaces `lw a0,16(a0); jal DrawOTag` in GsDrawOt)
    lui t0, %hi(VARS)
    addiu t0, t0, %lo(VARS)
    lw t1, 4(t0)            # last change: undone only if it is in THIS list (a list is drawn again only after
    lw t5, 4(a0)            # its last drawing is over; the game queues 2 lists a frame without waiting)
    lw t6, 0(a0)
    sltu t3, t1, t5
    bne t3, zero, SD_1
    addiu t7, zero, 4
    sllv t6, t7, t6
    addu t6, t6, t5
    sltu t3, t1, t6
    beq t3, zero, SD_1
    lw t2, 12(t0)
    lw t3, 0(t1)
    lw t4, 8(t0)
    bne t3, t2, SD_0
    nop
    sw t4, 0(t1)
SD_0:
    sw zero, 4(t0)
SD_1:
    lw t1, 0(t0)            # block of the last voice line
    lui t4, MAGHI
    beq t1, zero, SD_GO
    ori t4, t4, MAGLO
    lw t3, 0(t1)
    nop
    bne t3, t4, SD_GO
    addiu t5, t1, 4
    jr t5                   # block + 4 (t1 = block, a0 = GsOT)
    nop
SD_GO:
    lw a0, 16(a0)
    j DRAWOTAG
    nop
"""

BLOCK = r"""
BLK:
    .word MAGIC
    b DRAW                  # +4
    nop
    b BVON                  # +12
    nop

BVON:                       # sound interrupt, t1 = block: note this sample's line (if it has one)
    lui t0, 0x8020
    lbu t2, -0x15d2(t0)     # sample (VAG) number
    lhu t3, %lo(NVAG)(t1)
    nop
    sltu t6, t2, t3
    beq t6, zero, BV_GO
    sll t2, t2, 2
    addu t2, t2, t1
    lhu t3, %lo(VTAB)(t2)   # its text (offset in the block; 0 = none)
    lhu t4, %lo(VTAB+2)(t2) # frames
    beq t3, zero, BV_GO
    nop
    sw t3, %lo(CUR)(t1)
    sw t4, %lo(DUR)(t1)
    lui t0, %hi(VSYNC)
    lw t5, %lo(VSYNC)(t0)
    lui t0, %hi(VARS)
    sw t5, %lo(START)(t1)
    sw t1, %lo(VARS)(t0)
BV_GO:
    j KEYON
    nop

DRAW:                       # a0 = GsOT, t1 = block
    addiu sp, sp, -48
    sw ra, 16(sp)
    sw a0, 20(sp)
    sw s1, 24(sp)
    move s1, t1
    lui t0, %hi(VSYNC)
    lw t2, %lo(VSYNC)(t0)
    lw t3, %lo(START)(s1)
    lw t4, %lo(DUR)(s1)
    subu t2, t2, t3
    sltu t5, t2, t4
    bne t5, zero, DR_ON
    lui t0, %hi(VARS)       # nothing due: forget this block (its memory may be reused: S00's menu block)
    lw t2, %lo(VARS)(t0)
    nop
    bne t2, s1, DR_GO
    nop
    b DR_GO
    sw zero, %lo(VARS)(t0)
DR_ON:
    lw t2, %lo(CUR)(s1)
    lw t3, %lo(DRAWN)(s1)
    nop
    beq t2, t3, DR_HAVE
    nop
    sw t2, %lo(DRAWN)(s1)
    bal RENDER
    addu a0, s1, t2
DR_HAVE:
    addiu a0, s1, %lo(TRECT)
    jal LOADIMAGE
    addiu a1, s1, %lo(TBUF)
    addiu a0, s1, %lo(CRECT)
    jal LOADIMAGE
    addiu a1, s1, %lo(PAL)
    lw t1, %lo(FLIP)(s1)    # two sprites, used in turn (one may still be in a list being drawn)
    nop
    xori t1, t1, 1
    sw t1, %lo(FLIP)(s1)
    addiu t2, s1, %lo(SPRA)
    beq t1, zero, DR_ADD
    nop
    addiu t2, s1, %lo(SPRB)
DR_ADD:                     # screen position: relative to the drawing offset of the current drawing environment
    lui t0, %hi(DRAWENV)    # (libgpu's copy from PutDrawEnv: clip x, y, w, h, offset x, y; missions: 160, 120)
    lh t3, %lo(DRAWENV)(t0)
    lh t4, %lo(DRAWENV+8)(t0)
    lh t5, %lo(DRAWENV+2)(t0)
    lh t6, %lo(DRAWENV+10)(t0)
    subu t4, t4, t3         # dx
    subu t6, t6, t5         # dy
    lh t7, %lo(DRAWENV+6)(t0)   # clip height: 480-line screens (menus, story debriefs) get the picture at
    addiu t8, zero, SY          # double height (else squashed), at the bottom of the screen
    slti t9, t7, 400
    xori t9, t9, 1              # t9 = 1: double height
    beq t9, zero, DA_Y
    nop
    addiu t8, t7, YBOT2
    lui t7, 0x801F              # story debrief (mode byte $801F3B62 = 4): its dialogue box fills the bottom,
    lbu t7, 0x3B62(t7)          # so the subtitle goes to the top of the screen instead
    nop
    addiu t7, t7, -4
    bne t7, zero, DA_Y
    nop
    addiu t8, zero, YTOP2
DA_Y:
    addiu t3, zero, SX
    subu t3, t3, t4         # x0
    subu t5, t8, t6         # y0
    lw t6, %lo(CUR)(s1)     #BOX black box behind the text (menus: the game's own text is under it):
    nop                     #BOX the 4 bytes before the text = {x, y, width / 2, height}
    addu t6, t6, s1         #BOX
    lbu t7, -4(t6)          #BOX
    lbu t8, -3(t6)          #BOX
    addu t7, t7, t3         #BOX
    sllv t8, t8, t9         #BOX
    addu t8, t8, t5         #BOX
    sh t7, 8(t2)            #BOX
    sh t8, 10(t2)           #BOX
    lbu t7, -2(t6)          #BOX
    lbu t8, -1(t6)          #BOX
    sll t7, t7, 1           #BOX
    sllv t8, t8, t9         #BOX
    sh t7, 12(t2)           #BOX
    sh t8, 14(t2)           #BOX
    sh t3, PO+8(t2)
    sh t5, PO+10(t2)
    sh t5, PO+18(t2)
    sh t3, PO+24(t2)
    addiu t3, t3, TW
    addiu t6, zero, TH
    sllv t6, t6, t9
    addu t5, t5, t6
    sh t3, PO+16(t2)
    sh t5, PO+26(t2)
    sh t3, PO+32(t2)
    sh t5, PO+34(t2)
                            # insert the sprite right after the list's own entry org[0] (drawn after
    lw t3, 20(sp)           # every other entry; the game resets the entries each frame; undone next frame anyway).
    lui t5, 0x00ff          # Never after the list's closing packet: libgs moves/shares that one (GsSortOt).
    lw t3, 4(t3)            # ot->org: entry 0 is drawn last (the list starts at ot->tag = the top entry)
    ori t5, t5, 0xffff
    lw t4, 0(t3)            # its tag
    addiu t6, s1, %lo(SPRA)
    and t7, t4, t5          # its next item
    and t6, t6, t5
    beq t7, t6, DA_SKIP     # (one of ours, from a list that was not reset: skip it)
    addiu t6, s1, %lo(SPRB)
    and t6, t6, t5
    bne t7, t6, DA_LINK
    nop
DA_SKIP:
    lui t6, 0x8000
    or t6, t7, t6
    lw t7, 0(t6)
    nop
    and t7, t7, t5
DA_LINK:
    lui t6, PLENHI
    or t6, t6, t7
    sw t6, 0(t2)            # our sprite -> the old next item
    lui t7, %hi(VARS)
    addiu t7, t7, %lo(VARS)
    sw t3, 4(t7)            # remember the entry we change (undone next frame)
    sw t4, 8(t7)
    and t8, t2, t5
    lui t9, 0xff00
    and t4, t4, t9
    or t4, t4, t8
    sw t4, 12(t7)
    sw t4, 0(t3)            # org[0] -> our sprite
DR_GO:
    lw a0, 20(sp)
    lw ra, 16(sp)
    lw s1, 24(sp)
    lw a0, 16(a0)           # ot->tag, as GsDrawOt did
    j DRAWOTAG
    addiu sp, sp, 48

RENDER:                     # a0 = text {y, x, letters, [10, x, letters], 0} -> TBUF (1 black, 2 white); s1 = block
    addiu sp, sp, -40
    sw ra, 36(sp)
    sw s2, 8(sp)
    sw s3, 12(sp)
    sw s4, 16(sp)
    sw s5, 20(sp)
    sw s6, 24(sp)
    move s2, a0
    addiu t0, s1, %lo(TBUF)
    addiu t1, zero, TWORDS
BR_CLR:
    sw zero, 0(t0)
    addiu t1, t1, -1
    bne t1, zero, BR_CLR
    addiu t0, t0, 4
    lbu s4, 0(s2)           # y of the first line
    lbu s3, 1(s2)           # x
    addiu s2, s2, 2
BR_CH:
    lbu t0, 0(s2)
    addiu s2, s2, 1
    beq t0, zero, BR_RET
    addiu t1, t0, -10
    bne t1, zero, BR_GL
    nop
    lbu s3, 0(s2)           # next line: its x
    addiu s2, s2, 1
    b BR_CH
    addiu s4, s4, 10
BR_GL:
    addiu t0, t0, -32
    sltiu t1, t0, 95
    bne t1, zero, BR_G2
    nop
    move t0, zero
BR_G2:
    sll t1, t0, 3
    sll t0, t0, 1
    addu t0, t0, t1         # * 10 bytes a glyph
    addiu t1, s1, %lo(BFONT)
    addu s5, t0, t1
    move s6, zero           # row
BR_ROW:
    addu t0, s5, s6
    lbu t7, 0(t0)
    move t8, zero           # column
BR_COL:
    beq t7, zero, BR_ROWN
    andi t0, t7, 0x80
    beq t0, zero, BR_COLN
    nop
    addu a1, s3, t8
    sw t7, 28(sp)
    sw t8, 32(sp)
    bal INK
    addu a2, s4, s6
    lw t7, 28(sp)
    lw t8, 32(sp)
BR_COLN:
    sll t7, t7, 1
    andi t7, t7, 0xff
    b BR_COL
    addiu t8, t8, 1
BR_ROWN:
    addiu s6, s6, 1
    sltiu t0, s6, 9
    bne t0, zero, BR_ROW
    nop
    lbu t0, 9(s5)           # advance
    nop
    b BR_CH
    addu s3, s3, t0
BR_RET:
    lw ra, 36(sp)
    lw s2, 8(sp)
    lw s3, 12(sp)
    lw s4, 16(sp)
    lw s5, 20(sp)
    lw s6, 24(sp)
    jr ra
    addiu sp, sp, 40

INK:                        # a1 = x, a2 = y: white pixel, black outline around it
    addiu sp, sp, -24
    sw ra, 20(sp)
    bal PX
    addiu a3, zero, 2
    addiu a3, zero, 1
    addiu a1, a1, 1
    bal PX
    nop
    addiu a2, a2, 1
    bal PX
    nop
    addiu a1, a1, -1
    bal PX
    nop
    addiu a2, a2, -2
    bal PX
    nop
    addiu a1, a1, -1
    bal PX
    addiu a2, a2, 1
    lw ra, 20(sp)
    addiu a1, a1, 1         # (back to the pixel)
    jr ra
    addiu sp, sp, 24

PX:                         # TBUF pixel (a1, a2) = a3; a3 = 1 (outline) only where still empty
    sltiu t0, a1, TW
    beq t0, zero, PX_R
    sltiu t0, a2, TH
    beq t0, zero, PX_R
    sll t0, a2, 7
    srl t1, a1, 1
    addu t0, t0, t1
    addu t0, t0, s1
    lbu t2, %lo(TBUF)(t0)
    andi t3, a1, 1
    sll t3, t3, 2
    srlv t4, t2, t3
    andi t4, t4, 15
    addiu t5, zero, 2
    beq a3, t5, PX_W
    nop
    bne t4, zero, PX_R
    nop
PX_W:
    addiu t6, zero, 15
    sllv t6, t6, t3
    nor t6, t6, zero
    and t2, t2, t6
    sllv t7, a3, t3
    or t2, t2, t7
    sb t2, %lo(TBUF)(t0)
PX_R:
    jr ra
    nop

    .align 2
CUR:
    .word 0
DRAWN:
    .word 0
DUR:
    .word 0
START:
    .word 0
FLIP:
    .word 0
TRECT:
    .half TVX, TVY, TWH, TH
CRECT:
    .half TCX, TCY, 16, 1
PAL:
    .half 0, 0x8000, 0x7fff, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
SPRA:
    .word PTAG
    .word 0x60000000, 0, 0  #BOX tile (black) before the picture, in the same packet
    .word 0x2c808080
    .half SX, SY, TUV0, TCLUT
    .half SX2, SY, TUV1, TTPAGE
    .half SX, SY2, TUV2, 0
    .half SX2, SY2, TUV3, 0
SPRB:
    .word PTAG
    .word 0x60000000, 0, 0  #BOX tile (black) before the picture, in the same packet
    .word 0x2c808080
    .half SX, SY, TUV0, TCLUT
    .half SX2, SY, TUV1, TTPAGE
    .half SX, SY2, TUV2, 0
    .half SX2, SY2, TUV3, 0
TBUF:
    .space TBYTES
BFONT:
    .byte FONTBYTES
    .align 2
NVAG:
    .half NVAGV, 0
VTAB:
"""


def consts():
    v0 = TVY - 256
    return dict(MAGHI=MAGIC >> 16, MAGLO=MAGIC & 0xFFFF, KEYON=KEYON, DRAWOTAG=DRAWOTAG, LOADIMAGE=LOADIMAGE,
                VSYNC=VSYNC, DRAWENV=DRAWENV, VARS=VARS, MAGIC=MAGIC, TVX=TVX, TVY=TVY, TCX=TCX, TCY=TCY, TWH=TW // 4, TH=TH,
                TW=TW, TWORDS=TW * TH // 8, TBYTES=TW * TH // 2, SX=SX, SY=SY, SX2=SX + TW, SY2=SY + TH,
                TUV0=v0 << 8, TUV1=(TW - 1) | v0 << 8, TUV2=(v0 + TH - 1) << 8, TUV3=(TW - 1) | (v0 + TH - 1) << 8,
                TCLUT=(TCY << 6) | (TCX >> 4), TTPAGE=(TVX // 64) | (1 << 4), YBOT2=-(2 * TH + 20), YTOP2=24)   # 480-line screens: text ends at line 460 (DuckStation shows ~14-466); debriefs: lines 24-68


def subst(src, c):
    import re
    for k in sorted(c, key=len, reverse=True):
        src = re.sub(r"\b%s\b" % k, str(c[k]), src)
    return src


def stub_files(exe):
    """Patch the resident stub and hooks into the program (bytes) -> bytes."""
    exe = bytearray(exe)
    c = consts()
    off = lambda a: a - 0x801B6800
    for src, at, room in ((STUB_VON, VON, VON_ROOM), (STUB_DRAW, SUBDRAW, SUBDRAW_ROOM)):
        code, _ = assemble(subst(src, c), at)
        assert len(code) <= room, (hex(at), len(code), room)
        exe[off(at):off(at) + len(code)] = code
    exe[off(VARS):off(VARS) + 16] = bytes(16)
    for a in HOOKS_KEYON:
        assert struct.unpack_from("<I", exe, off(a))[0] == 0x0C000000 | (KEYON >> 2) & 0x3FFFFFF, hex(a)
        struct.pack_into("<I", exe, off(a), 0x0C000000 | (VON >> 2) & 0x3FFFFFF)
    assert struct.unpack_from("<II", exe, off(GSDRAWOT_LW)) == (0x8C840010, 0x0C000000 | (DRAWOTAG >> 2) & 0x3FFFFFF)
    struct.pack_into("<II", exe, off(GSDRAWOT_LW), 0x0C000000 | (SUBDRAW >> 2) & 0x3FFFFFF, 0)
    return bytes(exe)


def lines_for(bank):
    """{vag number: English} for one bank (voices.tsv; '-' = none)."""
    out = {}
    for ln in open(os.path.join(paths.ROOT, "script", "en", "voices.tsv"), encoding="utf8"):
        if ln.strip() and not ln.startswith("#"):
            s, text = ln.rstrip("\n").split("\t", 1)
            if s.startswith(bank + "_") and text.strip() != "-":
                out[int(s[len(bank) + 1:]) + 1] = text.strip()
    return out


def encode(text):
    lines = smallfont.wrap(text, WRAP)
    if len(lines) > 2:
        raise ValueError("voice subtitle longer than 2 lines: %r" % text)
    y = 1 if len(lines) == 2 else 11
    out = [y]
    for i, ln in enumerate(lines):
        if i:
            out.append(10)
        out.append(max(1, (TW - smallfont.width(ln)) // 2))
        out += [ord(ch) for ch in ln]
    return bytes(out + [0])


def boxed(text):
    """{x, y, width / 2, height} of the black box behind the encoded text, then the text."""
    lines = smallfont.wrap(text, WRAP)
    x = max(0, min((TW - smallfont.width(ln)) // 2 for ln in lines) - 3)
    w = TW - 2 * x
    y, h = (0, TH) if len(lines) == 2 else (TH - 12, 12)
    return bytes([x, y, w // 2, h]) + encode(text)


def block(bank, nvag, seconds, box=False):
    """The block for one bank: code + font + texts. seconds: {vag: sample length}. box: black box behind the text."""
    lines = lines_for(bank)
    c = consts()
    c.update(NVAGV=nvag + 1, FONTBYTES=", ".join(str(b) for b in smallfont.data()),
             PO=12 if box else 0, PTAG=(12 if box else 9) << 24, PLENHI=(12 if box else 9) << 8)
    src = "\n".join(ln for ln in BLOCK.split("\n") if box or "#BOX" not in ln)
    src = subst(src, c)
    code, sym = assemble(src, 0x80000000)
    base = len(code) + 4 * (nvag + 1)
    tab, texts = bytearray(), bytearray()
    for v in range(nvag + 1):
        if v in lines:
            frames = max(MINF, int(seconds.get(v, 1.0) * 60) + HOLD)
            if box:
                texts += boxed(lines[v])[:4]
            tab += struct.pack("<HH", base + len(texts), frames)
            texts += encode(lines[v])
        else:
            tab += struct.pack("<HH", 0, 0)
    out = code + bytes(tab) + bytes(texts)
    assert len(out) < 0x8000
    return out + bytes((-len(out)) % 16)


def with_block(raw, bank, seconds):
    """Sound bank file with the block inserted after its VAB header (before the body)."""
    n = struct.unpack_from("<I", raw)[0]
    offs = list(struct.unpack_from("<%dI" % n, raw, 4))
    hdr, body = offs[-2], offs[-1]
    assert raw[hdr:hdr + 4] == b"pBAV"
    ps = struct.unpack_from("<H", raw, hdr + 0x12)[0]
    assert body - hdr == 0xA20 + ps * 512, (bank, body - hdr, ps)
    nvag = struct.unpack_from("<H", raw, hdr + 0x16)[0]
    blk = block(bank, nvag, seconds)
    offs[-1] = body + len(blk)
    head = struct.pack("<I", n) + struct.pack("<%dI" % n, *offs)
    return head + raw[len(head):body] + blk + raw[body:], len(blk)


# S00 (resident bank, control-room callouts on the start menu / pilot select): its file cannot hold the block
# (the menu files load at $80013000, 264 bytes after its header), so the block lives in the movie player's
# resident area (moviesubs.py copies it to S00BLK before every movie; the opening movie plays before the menus;
# that area is untouched on the menus). S00 gets only a small trampoline after its VAB header: it checks the
# block's start and end marks, else plays the sound as usual. Missions overwrite S00's header area ($800115F0..),
# trampoline included, so the trampoline exists only while S00 is the menu bank.
TRAMP = r"""
TR:
    .word MAGIC
    b TR_NO                 # +4: never the current block (BVON notes S00BLK), kept for the layout
    nop
    lui t1, %hi(S00BLK)     # +12, sound interrupt: t0-t5
    addiu t1, t1, %lo(S00BLK)
    lui t4, MAGHI
    ori t4, t4, MAGLO
    lw t2, 0(t1)
    lw t3, S00END(t1)
    bne t2, t4, TR_K
    nop
    bne t3, t4, TR_K
    addiu t5, t1, 12
    jr t5
    nop
TR_K:
    j KEYON
    nop
TR_NO:
    lw a0, 16(a0)
    j DRAWOTAG
    nop
"""


def s00_block():
    """(address, bytes) of S00's block in the movie player's resident area (moviesubs.SETB = its end)."""
    import moviesubs
    idx = json.load(open(os.path.join(paths.ROOT, "work", "audio", "vab2", "index.json")))
    raw = open(os.path.join(paths.DISCDIR, "S", "S00.BIN"), "rb").read()
    n = struct.unpack_from("<I", raw)[0]
    hdr = struct.unpack_from("<%dI" % n, raw, 4)[-2]
    blk = block("S00", struct.unpack_from("<H", raw, hdr + 0x16)[0],
                {x["vag"]: x["sec"] for x in idx if x["bank"] == "S00"}, box=True)
    blk += struct.pack("<IIII", MAGIC, 0, 0, 0)
    return (moviesubs.SETB - len(blk)) & ~15, blk


def s00_file():
    at, blk = s00_block()
    raw = open(os.path.join(paths.DISCDIR, "S", "S00.BIN"), "rb").read()
    n = struct.unpack_from("<I", raw)[0]
    offs = list(struct.unpack_from("<%dI" % n, raw, 4))
    body = offs[-1]
    c = dict(consts(), S00BLK=at, S00END=len(blk) - 16)
    tr, _ = assemble(subst(TRAMP, c), 0x80010000 + body)
    tr += bytes((-len(tr)) % 16)
    assert 0x80010000 + body + len(tr) <= 0x80013000      # the menu files load at $80013000
    offs[-1] = body + len(tr)
    head = struct.pack("<I", n) + struct.pack("<%dI" % n, *offs)
    return head + raw[len(head):body] + tr + raw[body:]


def files(log=print, exe=None):
    """exe: the program as patched so far (other tools change it too)."""
    idx = json.load(open(os.path.join(paths.ROOT, "work", "audio", "vab2", "index.json")))
    out, total = {}, 0
    for k in range(7, 21):
        bank = "S%02d" % k
        if not lines_for(bank if k != 20 else "S07"):
            continue
        secs = {x["vag"]: x["sec"] for x in idx if x["bank"] == bank}
        raw = open(os.path.join(paths.DISCDIR, "S", bank + ".BIN"), "rb").read()
        new, size = with_block(raw, bank if k != 20 else "S07", secs)
        out["S/%s.BIN" % bank] = new
        total = max(total, size)
    if lines_for("S00"):
        out["S/S00.BIN"] = s00_file()
    exe = exe or open(os.path.join(paths.DISCDIR, "SLPS_027.91"), "rb").read()
    out["SLPS_027.91"] = stub_files(exe)
    log(f"voice subtitles: {len(out) - 1} banks, block up to {total} bytes each")
    return out


if __name__ == "__main__":
    for f, d in files().items():
        print(f, len(d))
