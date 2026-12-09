r"""Staff roll (ending, overlay P/HARA2): English caption cards in the black bar under the roll.

The roll scrolls the names (sheets in H1/T36) up 1 pixel a frame; HARA2 counts its frames in the word $8012AB84
(0 .. 14000 = $36B0, the loop ends there). Each card below is keyed to the roll position of its Japanese heading
(ROLL: the heading is at screen line 200 when the counter = ROLL - 375) and shown from when the heading enters at
the bottom (counter = ROLL - 555) until the next card. Keyed to the game's own counter: stays in step at any CD
speed. English-only stretches of the roll (music crew) get an empty card. Long name lists (key animation, camera,
backgrounds ...) get the role only (as Yamato Game 2); names are romanized as the OVA's own English credits
(Macross Compendium) where those exist, else our reading of the kanji (docs/DECISIONS.md).

Where the code lives: a voicesubs.py block (same drawing: double-height picture at the bottom of the 480-line
screen, black box behind). It is no disc file: build_disc.py writes it to the free sectors at the end of the data
track and points the unused file number $40F (overlay position table) at it. HARA2's call that handles T37
(+$8BC jal $8012A940) goes to LOADSTUB (resident, 56 bytes in an error message of the program): T37 handling as
before, then the game's loader reads $40F to $800A98A0 (after T37 at $80013000; the area held H1/T36, loaded just
before and 85 KB larger, unused during the roll), then CINIT makes the block the current one (VARS). The block's
tick (+4) reads the roll counter every frame and picks the card; it forgets itself (DUR 0) when HARA2 is no longer
loaded or the roll is over. Picture at video memory (448,480), palette (448,504): free during the whole roll
(checked in dumps F8700-F22000).

  python -X utf8 -I tools/endcredits.py     -> sizes
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import voicesubs as vs
from mipsasm import assemble

T37 = "H1/T37.BIN"
T37AT = 0x80013000
ROOM_END = T37AT + 702332            # H1/T36's size: the area after T37 is T36's leftover
HARA2 = "P/HARA2.BIN"
H2_BASE = 0x8012A000
H2_CALL = 0x8012A8BC                 # jal $8012A940 (T37 handler), a0 = $80013000
H2_SIG = 0x8012A86C                  # addiu a0,zero,$124: HARA2 is loaded
COUNTER = 0x8012AB84
LEAD, END = 555, 14000

# (roll position of the Japanese heading, English). "" = no card (English on screen, or a gap).
# (roll position of the heading, English). "Role: name, name, ..." too long for one 2-line caption is split into
# several cards spread over the stretch until the next heading (cards(); each shown at least MINCARD frames).
# Names: the OVA's English credits (Macross Compendium) / ANN where listed, else our reading of the kanji.
CARDS = [
    (1260, "GAME STAFF\nDevelopment: R Co., Ltd. - Hiroyuki Otsuki"),
    (1382, "Director: Toshio Inomata"),
    (1442, "Planner: Takahiro Uchiyama"),
    (1502, "Main Program: Toshio Inomata"),
    (1562, "Program: Takahiro Hara"),
    (1622, "3D Program: Juichi Niibori"),
    (1682, "Support Program: Juichi Niibori"),
    (1737, "Graphic Chief: Toshihiro Hirosawa"),
    (1802, "3D Modeling: Toshihiro Hirosawa, Takeshi Takenaka"),
    (1882, "3D Motion: Toshihiro Hirosawa, Takeshi Takenaka"),
    (1962, "CHARACTER GRAPHICS\nProduction: Astro Vision - Tetsuhisa Yamada"),
    (2042, "Key Animation: Kazuo Takigawa, Yasuhiro Hayashi"),
    (2122, "In-between Animation: Studio Gash - Hiroyuki Saito, Tatsuro Arai, Akifumi Takahashi, "
           "Shintaro Tsubota, Teppei Takeya, Yoshinao Suzuki"),
    (2285, "Animation Management: Ryuji Kumano"),
    (2322, "CG: Yoshito Kuwa"),
    (2382, "Sound Design: Koji Yoshimura"),
    (2450, "Game Mechanical Design: Shoji Kawamori"),
    (2532, "Motion Supervisor: Ichiro Itano"),
    (2700, ""),
    (2905, "MOVIE STAFF\nOriginal Animation Staff"),
    (3005, "Planning: Yoshimasa Ohnishi, Takashi Mogi, Tatsuo Miyata, Isamu Asami"),
    (3142, "Producers: Kaya Ohnishi, Minoru Takanashi, Yoshio Tsuda, Sonohiro Mizuhara, Hirotake Kanda"),
    (3282, "Original Story: Studio Nue / Shoji Kawamori"),
    (3342, "Script: Keiko Nobumoto"),
    (3402, "Storyboards: Shoji Kawamori, Shinichiro Watanabe, Shinji Higuchi"),
    (3502, "Chief Director: Shoji Kawamori"),
    (3562, "Director: Shinichiro Watanabe"),
    (3622, "Original Character Design: MASAYUKI"),
    (3682, "Special Effects Director: Ichiro Itano"),
    (3742, "Art Director: Katsufumi Haryu"),
    (3802, "Color Design: Kayoko Nishi"),
    (3862, "Music: Yoko Kanno"),
    (3922, "Sound Director: Masafumi Mima"),
    (3982, "Director of Photography: Akihiko Takahashi"),
    (4042, "Editing: Shuichi Kakesu"),
    (4102, "Setting / Mechanical Setting: Kazutaka Miyatake, Shoji Kawamori"),
    (4182, "Setting: Kiyomi Tanaka, Yoshinori Sayama"),
    (4262, "Animation Directors: Vol.1 MASAYUKI, Vol.2 Atsushi Aono, Vol.3 (and Unit Director) Yuji Moriyama, "
           "Vol.4 and Movie Yasuhiro Seo"),
    (4422, "Mechanical Animation Director: Masami Goto"),
    (4482, "Key Animation: Yutaka Kamogawa, Yasushi Muraki, Tomohiro Kawahara, Koichi Arai, Toshihiro Kawamoto, "
           "Masami Goto, Kenji Mizuhata, Masahito Yamashita, Takao Yoshino, Mamoru Kurosawa, Takahiro Kimura, "
           "Eiji Yamanaka, Fumiko Yoshida, Asako Nishida, Masatsugu Arakawa, Hideaki Anno, Yoshimitsu Ohashi, "
           "Hiroshi Osaka, Yoshihiro Kitano, Masahiro Sekino, Hiroshi Kojina, Satoru Nakamura, Soichiro Matsuda, "
           "Hiromi Muranaka, Takeshi Honda, Kazutaka Hara, Morifumi Naka, Masahiko Itojima, Yasuhiro Irie, "
           "Tatsuya Takahashi, Noriaki Tetsura, Tatsuya Tomaru, Kenichiro Katsura, Yoji Niizuma, Satoshi Ishino, "
           "Akira Inoue, Koichi Usami, Yoko Kikuchi, Joji Oshima, Yasuhiro Seo, Ichiro Itano"),
    (4802, "Concert Scene Animation: Koji Morimoto"),
    (4862, "Assistant Animation Directors: Katsutoshi Ogura, Takahiro Kishida, Kazuya Tsurumaki, Hiroshi Osaka"),
    (4942, "Animation Assistance: STUDIO D.A.S.T"),
    (5002, "In-between Check: Hitoshi Kagiyama, Yasuhiro Sekine, Junko Masubuchi, Masato Ujibe"),
    (5082, "In-between Animation: DR Movie"),
    (5142, "Color Key: Kayoko Nishi, Takako Morooka"),
    (5202, "Ink and Paint Check: Takako Morooka, Yukie Naka, Yoshie Murakami, Yasuhiko Mikajiri, Daka Ayakoji"),
    (5302, "Ink and Paint: DR Movie"),
    (5362, "Ink and Paint Assistance: Tokyo Carol, Light Foot"),
    (5442, "Backgrounds: Studio Fuga - Shuichi Hirowata, Akihito Fujimori, Terumi Ueno, Ikuko Ooka, Emi Kitahara, "
           "Kumiko Oshima, Kiyomi Enomoto, Shunsuke Suzuki, Katsufumi Haryu"),
    (5603, "Backgrounds: Studio Biho - Masaru Ota, Tatsuya Kushida, Yusuke Takeda, Jun Okabe, Tatsuro Iseri, "
           "Yasutaka Kondo, Masaru Sato, Hiroshi Kato, Shunichiro Yoshihara, Koji Iwamoto"),
    (5745, "Background Assistance: Kazuhiro Arai (Animaruya), Chikako Shibata (Kanon), Makoto Shiraishi, Kumi Nagumo, "
           "Yoshinori Ogawa (Telecom), Aiichiro Hirose, Kazuhiro Kinoshita, Shinji Kimura"),
    (5880, "Photography: STUDIO BOSTON"),
    (5942, "Chief Cameraman: Toyomitsu Nakajo"),
    (6002, "Camera Operators: Shinichi Sasano, Seiji Uchida, Yutaka Kurosawa, Masami Yoshida, Kenji Chikaoka, "
           "Nozomi Sakai, Hatsue Takahashi, Mikio Nakade"),
    (6122, "Photography Assistance: Atsuo Tsukioka (Azuhata Production), Hideki Imaizumi (Studio Cavern)"),
    (6202, "Special Effects: Toyohiko Sakakibara, Fumishi Saito, Setsuko Tamai, Kunji Tanifuji"),
    (6282, "Assistant Directors: Minoru Ohara, Osamu Mikasa"),
    (6362, "Computer Graphics: LINKS Corporation"),
    (6422, "CG Producers: Katsuyuki Sugimura, Hideki Nakano"),
    (6502, "CG Supervisor: Takahiko Akiyama"),
    (6562, "CG Director: Mitsunori Kataama"),
    (6622, "CG Designers: Shigeko Togame, Kaori Saito"),
    (6702, "CG Technical Staff: Ken Otani, Teruyuki Nagoshi, Chikara Nomoto"),
    (6802, "CG Production Manager: Keiichi Abe"),
    (6862, "Main Title / Sharon Symbol: Art Direction Katsuhisa Nagaishi, Graphic Design Takaaki Uesugi"),
    (6942, "Digital Graphic Design: Yoshinori Sayama"),
    (7045, ""),
    (8005, "Music Production: Victor Entertainment, Inc."),
    (8062, "Music Production Assistance: Borderline Inc."),
    (8130, ""),
    (8182, "Sound Effects: Kenji Shibasaki, Shizuo Kurahashi (Sound Box)"),
    (8262, "Mixing: Fujio Yamada (Techno Sound)"),
    (8322, "Sound Assistant: Takeshi Takadera (Techno Sound)"),
    (8382, "Recordists: Akira Nakano, Kenji Sakagami (Aoi Studio)"),
    (8462, "Sound Production Manager: Tadayuki Nukazuka"),
    (8522, "Film Processing: IMAGICA - Coordinator Akira Sakaguchi, Front Shigeru Takemura, "
           "Timing Hiroaki Hirabayashi, Optical Sachio Shibata"),
    (8682, "Research Cooperation: Kenichi Iyadomi, Yutaka Maseba, Haruyo Kanesaku, Nobuhiro Hayashi, Taro Yoshida, "
           "Emma Sachiko Kashiwaya (Sachi Co.), Douglas Crockford (Electric Communities), NEC, "
           "JASDF Public Affairs Office, Air Combat U.S.A., Crystal Soaring"),
    (8922, "Editing Research Cooperation: AVID JAPAN"),
    (8982, "Setting Cooperation: Masahiro Chiba"),
    (9042, "Vol.3 Production Cooperation: Studio Fantasia"),
    (9102, "Production: Triangle Staff"),
    (9162, "Production Manager: Hiroshi Hasegawa"),
    (9222, "Production Assistants: Takeshi Baba, Kiyoshi Yamamoto, Airi Shingyo, Yoshihiro Doi, "
           "Shigenori Masuhara, Kazumi Sekimoto"),
    (9322, "Producer: Minoru Takanashi"),
    (9382, "Assistant Producer: Shinji Nakashima"),
    (9442, "Produced by: Bandai Visual, Big West,\nMainichi Broadcasting, Shogakukan"),
    (9565, "(C) 1994 Big West / Macross Production Committee"),
    (9700, ""),
    (9942, "GAME EDITION STAFF"),
    (10002, "Director: Shoji Kawamori"),
    (10062, "Opening Movie Production: Satelight - Michiaki Sato, Yasuaki Takeuchi"),
    (10142, "Opening Theme"),
    (10262, "Ending Theme"),
    (10392, "Editing Studios: Eizo Tsushin, Videotec, Satelight"),
    (10492, "Sound Production: Omnibus Promotion - Tadayuki Nukazuka"),
    (10552, "Recording Director: Toshiki Kameyama"),
    (10612, "Sound Effects: Sound Box - Shizuo Kurahashi"),
    (10672, "Mixing: Toru Kumakura"),
    (10732, "Engineer: Emi Otsubo"),
    (10792, "Studio: OP Requiem"),
    (10852, "Data Conversion: Masayuki Itokazu, Takahisa Ishikawa"),
    (10982, "CAST"),
    (11022, "Isamu Dyson: Takumi Yamazaki"),
    (11082, "Guld Goa Bowman: Unsho Ishizuka"),
    (11142, "Myung Fang Lone: Rica Fukami"),
    (11202, "Sharon Apple: Mako Hyodo"),
    (11262, "Lucy: Megumi Hayashibara"),
    (11322, "Yang Neumann: Tomohiro Nishimura"),
    (11382, "Millard: Kenji Utsumi"),
    (11442, "Others: Hiroki Takahashi, Masashi Kimura, Masahiro Ogata, Toshihiro Arisawa, Takashi Yoshida"),
    (11620, "Music: Yoko Kanno (Macross Plus soundtracks)"),
    (11820, "Sales Promotion: Masaya Takahashi, Yutaka Okada, Takeshi Abe"),
    (11900, "Publicity: Itaru Shiraishi"),
    (11950, "Package Design: Hideaki Maedomo"),
    (11990, "Package CG: Hidetaka Tenjin"),
    (12170, "Special Thanks: Kaya Ohnishi, Shinichi Hirai, Yasushi Yatagai (Big West), Shiro Sasaki "
            "(Victor Entertainment), Minoru Takanashi (Bandai Visual), Kei Takashima (Studio Half Eye), "
            "Yuichiro Shimada, Masato Shimizu"),
    (12410, "Producer: Kohei Ozaki"),
    (12510, "Executive Producer: Koji Hayami"),
    (12610, "Chief Supervisor: Shoji Kawamori"),
    (12710, "Produced by: Shoeisha Co., Ltd., Big West"),
    (12830, "(C) 1994 Big West / Macross Production Committee\n(C) 2000 Big West"),
    (13100, ""),
]
BASE, PERCHAR = 30, 0.7  # a card stays up at least BASE + PERCHAR * its length in frames

def split(text):
    """One heading's text -> captions of at most 2 lines ("Role: a, b, ..." repeated per card)."""
    fits = lambda t: all(len(vs.smallfont.wrap(p, vs.WRAP)) == 1 for p in t.split("\n")) if "\n" in t \
        else len(vs.smallfont.wrap(t, vs.WRAP)) <= 2
    if fits(text):
        return [text]
    role, rest = text.split(": ", 1)
    parts, out, cur = [p for g in rest.split("; ") for p in [g]], [], []
    names = []
    for g in rest.split("; "):                       # "Studio - a, b; Studio2 - c" -> keep the studio with its names
        head, _, lst = g.rpartition(" - ")
        items = lst.split(", ")
        names += [(head + " - " if head and i == 0 else "") + n for i, n in enumerate(items)]
    for n in names:
        t = role + ": " + ", ".join(cur + [n])
        if cur and not fits(t):
            out.append(role + ": " + ", ".join(cur))
            cur = []
        cur.append(n)
    out.append(role + ": " + ", ".join(cur))
    assert all(fits(t) for t in out), out
    return out


def cards():
    """[(roll, text)]: long headings split; the pieces share the stretch to the next heading. Each card stays up
    at least BASE + PERCHAR * length frames, so the captions may fall a little behind the roll in dense
    stretches and catch up in the slower ones; a card never starts before its own heading."""
    want = []
    for i, (roll, text) in enumerate(CARDS):
        nxt = CARDS[i + 1][0] if i + 1 < len(CARDS) else END
        pieces = split(text)
        for k, t in enumerate(pieces):
            want.append((roll + k * (nxt - roll) // len(pieces), t, int(BASE + PERCHAR * len(t))))
    out = []
    for r, t, m in want:
        if out:
            r = max(r, out[-1][0] + out[-1][2])
        out.append((r, t, m))
    return [(r, t) for r, t, _ in out]


def lag():
    """(largest delay in frames of a card behind the moment it was meant for, that card)."""
    want = []
    for i, (roll, text) in enumerate(CARDS):
        nxt = CARDS[i + 1][0] if i + 1 < len(CARDS) else END
        pieces = split(text)
        want += [roll + k * (nxt - roll) // len(pieces) for k in range(len(pieces))]
    return max((r - w, t[:40]) for w, (r, t) in zip(want, cards()))


WALK = r"""
    lw t4, 0(t3)            # entry org[0]: walk to the item before the closing packet
    nop
CW_L:
    and t7, t4, t5
    lui t6, 0x8000
    or t6, t7, t6           # next item
    addiu t9, s1, %lo(SPRA)
    beq t6, t9, CW_OURS
    addiu t9, s1, %lo(SPRB)
    beq t6, t9, CW_OURS
    nop
    lw t8, 0(t6)
    nop
    and t9, t8, t5
    beq t9, t5, DA_LINK     # the next one ends the list (the closing packet): link here
    nop
    lw t9, 0(t9)            # the one after next (read at its 0x00xxxxxx address: the same RAM)
    nop
    and t9, t9, t5
    beq t9, t5, DA_LINK     # the one after next is the closing packet: link before the next one. That next
    nop                     # item ($801EBE94) is shared by both lists and rebuilt by the game right after
    move t3, t6             # GsDrawOt, while a real GPU is still drawing the list (PCSX-Redux draws instantly)
    b CW_L
    move t4, t8
CW_OURS:                    # one of ours (from a list not reset): take its place
    lw t7, 0(t6)
    nop
    and t7, t7, t5
"""

TICK = r"""
CINIT:                      # from LOADSTUB, after the block was loaded: this block becomes the current one
    lui t1, BLKHI
    ori t1, t1, BLKLO
    lui t0, %hi(VARS)
    sw zero, %lo(DRAWN)(t1)
    jr ra
    sw t1, %lo(VARS)(t0)
CTICK:                      # a0 = GsOT, t1 = block: pick the card for the roll counter, then the usual DRAW
    lui t0, %hi(H2_SIG)
    lw t2, %lo(H2_SIG)(t0)
    lui t3, SIGHI
    ori t3, t3, SIGLO
    bne t2, t3, CT_OFF
    lui t0, %hi(COUNTER)
    lw t2, %lo(COUNTER)(t0)
    nop
    sltiu t3, t2, ENDV
    beq t3, zero, CT_OFF
    addiu t4, t1, %lo(CTAB)
CT_L:
    lhu t3, 4(t4)           # next card's start
    nop
    sltu t3, t2, t3
    beq t3, zero, CT_L
    addiu t4, t4, 4
    lhu t3, -2(t4)          # this card's text
    lui t0, %hi(VSYNC)
    lw t5, %lo(VSYNC)(t0)
    addiu t6, zero, 1000
    sw t3, %lo(CUR)(t1)
    sw t5, %lo(START)(t1)
    b DRAW
    sw t6, %lo(DUR)(t1)
CT_OFF:
    b DRAW
    sw zero, %lo(DUR)(t1)   # DRAW then forgets this block
"""


def card_bytes(text):
    """{box} + encoded text (voicesubs format); "" = an empty card (no box)."""
    if not text:
        return bytes([0, 0, 0, 0, 11, 1, 0])
    if "\n" in text:
        for ln in text.split("\n"):
            assert len(vs.smallfont.wrap(ln, vs.WRAP)) == 1, ln
    else:
        assert len(vs.smallfont.wrap(text, vs.WRAP)) <= 2, text
    return vs.boxed(text.replace("\n", "\n"))


def block():
    """(load address, bytes) of the credits block appended to T37."""
    t37 = os.path.getsize(os.path.join(paths.DISCDIR, T37))
    at = (T37AT + t37 + 15) & ~15
    c = vs.consts()
    c.update(TVX=448, TVY=480, TCX=448, TCY=504, YBOT2=-(2 * vs.TH + 20))   # captions end at line 460 of 480 (DuckStation shows ~14-466), as the menus
    v0 = c["TVY"] - 256
    c.update(TUV0=v0 << 8, TUV1=(vs.TW - 1) | v0 << 8, TUV2=(v0 + vs.TH - 1) << 8,
             TUV3=(vs.TW - 1) | (v0 + vs.TH - 1) << 8, TCLUT=(c["TCY"] << 6) | (c["TCX"] >> 4),
             TTPAGE=(c["TVX"] // 64) | (1 << 4))
    c.update(NVAGV=0, FONTBYTES=", ".join(str(b) for b in vs.smallfont.data()), PO=20, PTAG=14 << 24, PLENHI=14 << 8,
             H2T37=0x8012A940, H2_SIG=H2_SIG, SIGHI=0x2404, SIGLO=0x0124, COUNTER=COUNTER, ENDV=END)
    src = vs.BLOCK.replace("    b DRAW                  # +4", "    b CTICK                 # +4")
    # the roll's list limits drawing to the picture (lines 60-419): our packet first opens the whole 320 x 480
    # screen again (GP0 E3/E4 drawing area), then the black box, then the picture. The next frame's PutDrawEnv
    # (GsSwapDispBuff) sets the game's own area again.
    import re
    src, nbox = re.subn(r"(sh t[78], )(8|10|12|14)(\(t2\)\s+#BOX)", lambda m: m.group(1) + str(int(m.group(2)) + 8) + m.group(3), src)
    assert nbox == 4, nbox
    assert src.count(".word 0x60000000, 0, 0  #BOX") == 2
    src = src.replace(".word 0x60000000, 0, 0  #BOX", ".word 0xe3000000, AREAE4, 0x60000000, 0, 0  #BOX")
    # the roll's two black bars (GsSortBoxFill, priority 0) come after org[0] and would cover the caption:
    # link the caption after them instead: the list ends bars -> shared item $801EBE94 -> closing packet, and the
    # caption goes before the shared item (the game rewrites that one right after GsDrawOt, before a real GPU
    # has reached it: linked after it, the caption showed in PCSX-Redux only, not in DuckStation).
    a = src.index("    lw t4, 0(t3)            # its tag")
    b = src.index("DA_LINK:")
    src = src[:a] + WALK + src[b:]
    c["AREAE4"] = 0xE4000000 | 319 | 479 << 10
    src = src + TICK + "\n    .align 2\nCTAB:\n"
    c.update(BLKHI=at >> 16, BLKLO=at & 0xFFFF)
    code, sym = assemble(vs.subst(src, c), 0x80000000)      # offsets (the code works at any address)
    sym = {k: v - 0x80000000 + at for k, v in sym.items()}
    cl = cards()
    starts = [max(0, roll - LEAD) for roll, _ in cl]
    assert starts == sorted(starts)
    tab, texts = bytearray(), bytearray()
    base = len(code) + 4 * (len(cl) + 2)
    rows = [(0, "")] + list(zip(starts, (t for _, t in cl)))
    for s, text in rows:
        b = card_bytes(text)
        tab += struct.pack("<HH", s, base + len(texts) + 4)
        texts += b
        texts += bytes((-len(texts)) % 4)
    tab += struct.pack("<HH", 0xFFFF, 0)
    out = code + bytes(tab) + bytes(texts)
    assert len(code) + len(tab) == base, (len(code), len(tab), base)
    out += bytes((-len(out)) % 16)
    assert at + len(out) <= ROOM_END, hex(at + len(out))
    return at, out, sym


LOADSTUB = r"""
LOADSTUB:                   # from HARA2 +$8BC (was jal $8012A940, a0 = $80013000 = T37)
    addiu sp, sp, -24
    sw ra, 16(sp)
    jal 0x8012a940          # HARA2's T37 handling, as before
    nop
    addiu a0, zero, 0x40f   # the block: unused file number $40F (its table entry points at the block's sectors)
    lui a1, BLKHI
    jal 0x801b8e70          # the game's own file loader (number, address)
    ori a1, a1, BLKLO
    jal CINITA
    nop
    lw ra, 16(sp)
    nop
    jr ra
    addiu sp, sp, 24
"""
STUB_AT, STUB_ROOM = 0x801B7528, 64     # libgpu's "GPU timeout:..." message (printed only if the GPU hangs) and
                                        # "LoadImage2" (a name printed only at debug level >= 2); a jump table follows
ENTRY = 0x801EA860 + 8 * 15             # file number $40F: an empty entry of the overlay position table, never used


def stub_exe(exe, sym, at):
    exe = bytearray(exe)
    o = STUB_AT - 0x801B6800
    assert exe[o:o + 4] == b"GPU " and exe[o + 0x34:o + 0x3E] == b"LoadImage2"
    code, _ = assemble(vs.subst(LOADSTUB, dict(BLKHI=at >> 16, BLKLO=at & 0xFFFF, CINITA=sym["CINIT"])), STUB_AT)
    assert len(code) <= STUB_ROOM, len(code)
    exe[o:o + len(code)] = code
    return bytes(exe)


def files(log=print, exe=None):
    """exe: the program as patched so far. -> {file: bytes}; "@ADDR" = data for the unused table entry (build_disc)."""
    at, blk, sym = block()
    h2 = bytearray(open(os.path.join(paths.DISCDIR, HARA2), "rb").read())
    o = H2_CALL - H2_BASE
    assert struct.unpack_from("<I", h2, o)[0] == 0x0C000000 | (0x8012A940 >> 2) & 0x3FFFFFF
    struct.pack_into("<I", h2, o, 0x0C000000 | (STUB_AT >> 2) & 0x3FFFFFF)
    exe = exe or open(os.path.join(paths.DISCDIR, "SLPS_027.91"), "rb").read()
    log(f"end credits: {len(CARDS)} cards, block {len(blk)} bytes at {at:#x}")
    return {HARA2: bytes(h2), "SLPS_027.91": stub_exe(exe, sym, at), "@%X" % ENTRY: blk}


if __name__ == "__main__":
    for f, d in files().items():
        print(f, len(d))
