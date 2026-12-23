# Macross Plus - Game Edition (PS1, Japan, SLPS-02791) - technical notes

To be translated the same way as the Yamato PSX games (..\Yamato PSX: CLAUDE.md, NOTES.md, docs\, Game 2, Game 3).
Original disc (read-only, never modified): `Macross Plus - Game Edition (Japan).cue` + Track 1 (MODE2/2352 data,
236,541 sectors) + Track 2 (CD audio). md5 Track 1 26d76787dffb32e527b6c4a56fcc972c, Track 2
b08c35f110bc7ce47a72fbbdaef9d73b (compare with Redump before release). (c) 1994 Big West / Macross Committee,
2000 Big West, program 2000 Shoeisha; sold by Takara. EBOOT.PBP in the folder = a PSP copy, not used.

## First survey (2026-12-07)
- Boot: SLPS_027.91 (PS-X EXE, load $801B7000, entry $801BA9E4). Files are opened BY NAME (CdSearchFile; list of
  names in \P\FILE.BIN and the program), so a rebuilt disc may move files (as in Yamato).
- Code overlays in \P (HARA0-5, NIIHORI, INITM, COMPROC, MOVIE, NLOAD, TEST); they still contain debug printf text.
- Data files (H0, H1, I, N0-N8, S): simple packs {u32 count, u32 offsets[count], items}. Items: TIM images
  (2,469: 2,363 4-bit, 106 8-bit), TMD models, VAB/SEQ sound (S = per-stage sound banks).
- tools/disc.py (from Game 3, skips the file on track 2) extracted everything to work/disc.

## Text = pictures (no text encoding to crack)
- No Shift-JIS story text anywhere; the only Shift-JIS string is the memory-card save title ＭＡＣＲＯＳＳ　ＰＬＵＳ
  (HARA5). Every Japanese sentence on screen is a pre-drawn 4-bit picture (white letters on black, CLUT).
- Story dialogue: H0\T04-T29 + H1\T30-T35 (32 files, 256-px-wide sheets, one line per ~24-px row): ~720 lines.
  I\SORTIEG1-4 / SORTIEI1-4 = launch scenes (Guld / Isamu), near-copies of H0\T28-29, H1\T30-35.
  I\SG*ST, SI*ST = small tables (line number, 0x7F, offset) - probably which picture line shows when.
- Prologue crawl (HARA0/HARA3 pictures), publisher card 発売 翔泳社 / 販売 タカラ (HARA0), memory-card messages
  (~35 lines, HARA5), staff credits (H1\T36, Japanese + English mixed).
- Already English: title, menus (STORY GAME, VS GAME, OPTION...), HUD, results, key config, stage/plane select,
  BGM list, "Next ISAMU Story".
- Boots in PCSX-Redux with --bios us (captures\boot): publisher card, then the prologue crawl.

## Sound and movies
- XA\V.XA: 32 channels, 18.9 kHz mono, 23 min = the voiced story dialogue (the dialogue pictures are its text).
- XA\M.XA, N.XA: 8-channel stereo music. VOICES.DA = the CD-audio track 2 (~3.4 min) = the song "Voices" (no subtitles).
- XA\M0-M8.STR: anime movies (208x160, 15 fps, 2 video + 2 audio channels each = two clips per file, see below).
  M0-M7 ~1-2.5 min each per channel, M8 = opening (song + clips, 4.4 min, one stereo channel).

## Disc rebuild (phase 1, 2026-12-07)
- tools/build_disc.py (from Game 3): a NEW copy of Track 1 with files replaced in place; grown files go into the
  150 unused sectors at the end of the data track (236391-236540). Track 1 keeps its size, so track 2 (CD audio,
  VOICES.DA at sector 236691) stays put; it is copied unchanged and the .cue lists both tracks.
- `build_disc.py same --all` (every data file rewritten) gives md5s equal to the original on both tracks.

## Game flow (Redux, captures/nav1, nav2)
- Boot: publisher card, prologue crawl, opening movie (M8), title "PUSH START button". START x4 = title menu;
  CIRCLE = STORY GAME -> NEW GAME -> GULD PLAY (plane/pilot screen) -> CIRCLE: M0 movie (Guld's launch), NOW
  LOADING, then the hangar scene: 3D, voiced, with the game's own subtitles cut from I\SORTIEG1.
  keys.lua: YM_T0=30 YM_GAP=4 YM_KEYS="START,START,START,START,CIRCLE,WAIT,CIRCLE,WAIT,CIRCLE,WAIT,CIRCLE".

## Launch-scene subtitles (I\SORTIE*.BIN, copies H0\T28-29, H1\T30-35)
- One 4-bit TIM, 256 wide, rows of 14 px (row r = y 14r..14r+13), one subtitle line per row; the game shows one
  row, or two consecutive rows together. Palette: 0 white letters, 1 outline (0x8421), 2 transparent.
- I\SG1ST etc. = 12 tables; table 0 looks like a timeline (row, 127, start) - not needed while rows stay in place.
- SORTIEG1 and H0\T28 are both in the file table (P\FILE.BIN) and differ only in palette position and a few
  pixels: both are translated. tools/sortie.py + script/en/sortie.json; tools/subpic.py draws English
  (DejaVu Sans Bold 10, 1-bit + 1-px outline, centred in the row).
- Checked on screen (test_s2, captures/s2b): rows 1-4, 6, 9-15 in English, timing and grouping unchanged.

## Movies have speech (Whisper large-v2, work/audio/M*_a*.srt)
- Each M0-M7.STR holds TWO different clips (video and audio channels 0 and 1): e.g. M0 ch0 = Guld's launch
  (BDI system check), M0 ch1 = the flashback fight. 16 voiced clips, ~250 Whisper lines (to check by ear).
- The movie picture is 208x160 with a black border, so English could be drawn in the black area below it.

## Who speaks where (2026-12-07, Whisper large-v2)
- XA\V.XA (32 channels, 340 Whisper lines, work/audio/vxa) = the voices of the scenes whose text is in the
  dialogue pictures (story scenes H0\T04-T27, launch scenes): e.g. "ガルド・ゴア・ボーマン……ゼントラーディの血を引く…"
  = SORTIEG1. Translating those pictures subtitles them; matching every clip to its line: phase 2.
- In-mission voice: the stage sound banks S\S07-S20 (VAB header + separate sample body in each pack;
  tools/vabx.py -> work/audio/vab, speech.txt) hold ~120 spoken lines (taunts and radio between Isamu, Guld,
  Lucy, Yang, Millard...; S20 repeats S07). Whisper mishears many (rate assumed 22,050 Hz - to confirm from the
  VAB tone settings). S00-S06 = effects (Whisper's "ご視聴ありがとう…" on them is a hallucination).
  The game shows NO text for these: Practice 1 watched for 80 s (captures/m1), only HUD graphics.
  -> need new subtitles drawn by our own code when a voice sample is played (as Eiyuu no Kiseki's battle voices:
  hook the sound call, look up the sample number, draw an English line in a free screen corner).

## Script dump (phase 2, 2026-12-07)
- tools/cutlines.py: every text picture cut into rows (story 24 px, launch 14 px); identical rows merged:
  734 distinct lines / 883 places, 8,826 Japanese characters. Read by eye (5 helpers, work/lines/ja_*.txt ->
  lines_ja.json); 703 of 734 match the V.XA Whisper transcripts closely, the rest differ only in Whisper's spelling.
- Story sheets: palette 0 white, 1-14 grey ramp dark->light, 15 transparent; letters anti-aliased with a dark edge,
  left-aligned. English: subpic.story_line (Cabin Condensed Bold 15, ~40 letters per row).
- English: script/en/story_a.tsv, story_b.tsv (debriefs H0/T04-T27), launch.tsv (I/SORTIE*; copies take the same
  English by Japanese text, tools/insert.py). tools/fitcheck.py measures each row (max 250 px).
- tools/insert.py NAME builds the disc with all picture text; tools/export_script.py -> script/Macross_script.xlsx.
- The debrief scenes follow WON missions only (losing Practice 1 gives Continue / Game End: captures/m2), so they
  need test jumps to review. Pressing RIGHT on GULD PLAY does not switch to Isamu (Isamu's story may unlock later).
- Memory search for armor values (captures/hp1, hp2): not found yet.

## Story flow, file numbers, debrief jumps (2026-12-07)
- Files are loaded by number = group*256 + entry (wrapper $801B8E70 -> $801B8F60; async $801B91A8). The game looks
  every name up once at boot into position tables; table pointers at $801EA950 (group 0 $801E9E10, 1 $801EA540
  = H0/T00.., 2, 3 $801EA770 = I/.., 4 $801EA860 = P/..). H0/T04 = $104, I/SORTIEG1 = $301, P/HARA1 = $40B.
- Overlays: $801B8A60(file $4xx) loads P/ overlay to $8012A000 and calls its entry. INITM ($406) lives at $800E0000.
- Story state: mode byte $801F3B62 (3 = launch + mission, 4 = debrief, 7 = next), pilot $801F3AC8 (0 Guld,
  1 Isamu), stage $801F3B0A (halfword), result $801F3B20 (0 = won; stage+1 after a win), debrief number $801F3B34.
- Launch scene: INITM $800E0C94 loads $300 + pilot*4 + stage + 1 (I/SORTIEG1-4, SORTIEI1-4).
- Debrief (overlay HARA1): file $104 + n (Guld, T04-T15) or $110 + n (Isamu, T16-T27); n = stage + 4*grade
  (table at HARA1+$D898; grade from score >= 100 / < -79 / between). Rows shown 1-3 at a time in a dialogue box
  with a portrait; CIRCLE advances. Box shows screen x 100-300: debrief rows max 195 px (fitcheck.py).
- Jump discs (test only): insert.py NAME --debrief K nops the run-mission call ($801B8684) and makes HARA1 read
  constants for n and pilot. NEW GAME -> GULD PLAY -> stage movie -> debrief T(K), repeating. Checked: j04, j05.

## Boot screens and title (2026-12-07)
- Boot order: Sony / PlayStation logos, Shoeisha logo, publisher card, prologue crawl, opening song movie, title.
- P/HARA3.BIN (overlay at $8012A000, runs the card + crawl): card = 4-bit TIM 320x160 at $11B8 (pixels 2:1 on
  screen, so text is drawn tall and squeezed); crawl = two 4-bit sheets ($9090 -> VRAM 512,0; $108D0 -> 576,0;
  rows 24 px) + 24 GsSPRITE records $DD8.. (u $E, v $F, w $8, tpage $C, clut $10, mx $18 = centre). Records 6, 12,
  22 are line endings drawn after 5, 11, 21. tools/prologue.py, script/en/prologue.tsv.
- Title: H1/T38.BIN (file $126, loaded by HARA0 to $80013000, unpacked by $80133650 using the pack's offsets).
  Item 14 = copyright 148x48 4-bit at VRAM (960,0); item 15 PUSH START (960,48). T38 must not grow: memory from
  $80081000 is overwritten before the pictures are copied out (only 248 bytes spare; a bigger version lost the
  flare animation, the last item). tools/title.py: 4 rows of 12 px, Cabin Condensed 13, incl. the credit line.
- HARA0 sprite records for the title at $9760..$A400 (copyright $98C8, PUSH START $98EC + blink line $9910).
- build_disc.py: files in `move` are moved first; a file may then grow in place into sectors freed after it.

## Whole-disc picture scan (2026-12-07, tools/timscan.py -> work/tims)
- 2,509 TIM pictures in all files (nested packs included), contact sheets checked one by one: Japanese only in the
  known text sheets + P/HARA5 (3 memory-card message sheets). Everything else English (menus, HUD, spec sheets,
  textures: U.N.SPACY, YF-21, SHARON APPLE ...). H0/T00 $5B228 pilot spec sheet says "GULD GOA BOMAN" (original
  English, left as is - user decision pending). HARA1 $54E38 result labels are cut into joined pieces (fine).

## Memory card messages (P/HARA5.BIN, tools/cardmsg.py, script/en/cardmsg.tsv)
- 3 sheets 256x240 4-bit at VRAM x 320/384/448, 10 rows of 24 px, story palette. Sprite records $41BC..$4904,
  whole 256-wide rows; row 0:0 = Yes / No (centres x 18 and 102). Seen on screen: title START x4 -> main menu
  (STORY GAME / VS GAME / OPTION / SAVE / LOAD), DOWN x4 + CIRCLE = LOAD; CROSS = back.

## Audio survey 2 (2026-12-07)
- M.XA / N.XA: 8 stereo channels each (music + Sharon Apple songs: lyrics only, no subtitles). The many sectors
  with submode 0 are padding (not XA audio: sound-group headers invalid). tools/xasplit.py.
- Sound banks: tones are keyed at their min note, e.g. centre 84 key 60 -> 11,025 Hz (the first export assumed
  22,050 = double speed: Whisper misheard). tools/vabx.py now exports every sample at its real rate
  (work/audio/vab2, index.json). S = file group 2 ($200 = S00, loaded at boot to $80010000 by INITM; $203 = S03).
- S00 (resident) holds 18 spoken control-room callouts (S00_19-36: "ターゲットドロー、スタンバイ", "LCR冷却システム…",
  "油圧系統圧力プラス1.85…") with no picture text anywhere -> need voice subtitles. S07-S20: mission voices.
- tools/asr.py runs faster-whisper large-v2 / large-v3 / large-v3-turbo (optionally with the silero speech
  detector); tools/asrmerge.py lines them up and picks a consensus. Whisper invents "ご視聴ありがとう…/チャンネル登録…"
  on music and effects: filtered.
- V.XA story voices vs picture text: 339 of 340 segments match a picture line; v05 9.8 s "俺がそんなヘマをするわけ
  ないだろ" has none (to check with the other models).
- SPU key-on is written in $801E0920 (sound library, called from $801E07B4): hook point for voice subtitles TBD.

## Movies (2026-12-07, tools/moviesubs.py)
- P/MOVIE.BIN (file $405) is loaded to $80050000 before every movie (Sony sample STR player). Table $80052580:
  17 entries x 36 bytes {name, 24-bit, ?, last frame, x, y, 320, 240, channel}: 0 M0 ch0 (Guld launch), 1 M6/0,
  2 M4/1, 3 M6/1, 4 M3/1, 5 M0/1, 6 M7/1, 7 M2/1, 8 M2/0, 9 M4/0, 10 M5/0, 11 M7/0, 12 M1/0, 13 M1/1, 14 M5/1,
  15 M3/0, 16 M8 ch2 (opening, full screen, song). PlayStr $80050114, strNext $80050A84 (frame header via
  $80050770: lw v0,8(a0) at $800507BC = frame number), MDEC strip callback $8005059C (LoadImage $801BC8D8 at
  $80050758). Buffers: ring $800537D0 (32 sectors), VLC $800637D0 / $8008B7D0 (160 KB each, story clips use
  ~26 KB), image strips $800B37D0 / $800BAFD0, variables to ~$800D37E0.
- Story clips: 24-bit picture at (56,28) .. y 197 (with a MACROSS PLUS logo bottom right inside the picture);
  y 198-239 black, full width -> subtitles there, uploaded as 24-bit lines.
- $800D3800-$800DFFFF is zero during movies but holds data during missions: not used.
- Emulator runs and Whisper cannot run together (headless Redux needs the GPU).

## The program's own file position table (2026-12-08) - IMPORTANT for any file that grows or moves
- The game never reads the disc directory: the program keeps {CdlLOC BCD min,sec,sector,0 ; u32 size} for every
  file in tables in its data (pointers at $801EA950; P/ files at $801EA860, MOVIE.BIN = entry 5 at program offset
  $34088). A grown/moved file loads with the OLD size from the OLD place unless that entry changes.
  tools/build_disc.py now updates the entry for every file whose position or size changed (fix_position_table).
- After loading an overlay the game zeroes {start, words} from a second table at $801E9D60 (8 bytes per
  overlay; entry 5 = MOVIE.BIN $80053760-$800D37E4). moviesubs.py starts MOVIE's range after its own tail.
- Debugging freezes: Redux pauses (0 % CPU) on a CPU exception; tools/redux.py now streams the emulator log to
  OUTDIR/log.txt ("First chance exception: ... from ADDR").

## Mission voices: how they play, and the voice subtitles (2026-12-08)
- Stage sound bank S/Sxx.BIN = pack {count, offsets}: SEQs, VAB header, VAB body (last). Voice exchange k = SEQ k:
  program change k, notes 60/62/64 = tones 0/1/2 (one sample each), timing in the SEQ (480 ticks/beat, 120 bpm).
  VAG number = program*3+tone+1 = sample name index + 1 (S11 program 6 = S11_15..17, confirmed in the emulator).
- Sound library (libsnd): voice key-on $801DEBA0 (called at $801DDDEC from the SEQ engine, $801DCA24 SsUtKeyOn);
  _svm_cur bank id byte $801FEA19, program $801FEA1E, VAG number $801FEA2E; VAB header of bank n: $801FE970[n];
  key-on mask flushed in the sound tick ($801E2A88, every frame - useless as a trigger). VSync counter $801F2E94.
- Load chain: during missions files load one after another from $800115F0 (fixed in INITM); a sound bank keeps
  file start .. body offset (next file = start + last offset), so data put between VAB header and body stays
  resident with its bank. S00 (boot, $80010000) cannot grow: the chain start is fixed.
- Graphics: DrawOTag $801BCC20; GsDrawOt $801C2550 (`lw a0,16(a0)` = ot->tag; GsOT {length, org, offset, point,
  tag}); LoadImage $801BC8D8. libgpu debug level byte $801EBDD6 = 0 always -> its debug strings ($801B73A0..,
  $801B73E0-$801B7437, $801B7498-$801B7527) are never printed: our resident stub lives there.
- Free in all 34 RAM / 32 video memory snapshots: VRAM x 960-1023, y 432-495 (subtitle picture + palette).
  RAM holes in BSS ($801F7768 8 KB = probably the memory card buffer) are NOT safe.
- Disc: S/S00-S24 are the last files of the data track, back to back, 150 free sectors after them;
  build_disc.py repacks that tail when one grows.
- Voice subtitles on screen (2026-12-08): drawing lists run from the top slot down to org[0], then the shared
  closing packet $801EBE80 (never link after it: GsSortOt moves it -> endless loop). Our sprite goes right after
  org[0]; two GsDrawOt per frame in missions (3D list, HUD list): the undo of our link only in the list being
  drawn. Screen position = wanted - (DRAWENV offset - clip corner), DRAWENV copy at $801EBDE4.
- S00 callouts play on the start menu and pilot select (SEQs 1/2, programs 15/16, about F2770-F3900 from boot);
  menu files H1/T38, H0/T00 load at $80013000 (S00's header part ends $80012EF8: 264 spare bytes). Their block
  lives in the movie player's resident area just below SETB $800AC650 (copied by MSTART before every movie;
  zero/untouched on all menu dumps); S00 holds only a trampoline after its VAB header that checks the block's
  start and end marks. The block forgets itself (CURBLK = 0) when its line is over.
- Story voices are XA clips 0-279 (V.XA file 1, channel table $801EAB5C, {offset, length} sectors $801EAC74,
  base = V.XA start; time in a channel = offset/32 * 0.2133 s). Debriefs (HARA1): Guld clip lists $80130134
  (11 per scene, n*22 bytes), Isamu $8013104C; launch scenes (INITM $800E0958): Guld $800EF10C, Isamu
  $800EF334 (12 per stage, 4 stages): Guld 259-279, Isamu 217-252. Clips 253-258 and 261 are in no list: never
  played (a cut Isamu/Yang/Lucy scene, incl. v05 9.8 s "任せておけって…" = clip 255) -> no subtitle needed.
- Debrief jump discs: HARA1 copies the pilot from $801F3B35 at its start; the jump must force that too (insert.py
  does, 2026-12-08), else Isamu scenes play Guld's script and voices (white bars = rows past the picture).
- Staff credits: H1/T36 ($124, loaded by overlay P/HARA2 at +$86C; T37 = $125 at +$8A8): 2 big pictures +
  12 sheets 256x256 4-bit (VRAM x 640..), names packed into strips (Japanese + English mixed), shown as many
  small sprites -> English cannot be redrawn in place (wider than kanji): plan = subtitle strip on a black box
  timed to the roll (as Yamato Game 2 tools/endcredits.py), names romanized.
- Ending jump (test only): insert.py NAME --ending runs HARA2 instead of the first mission (after the first
  stage movie). Boot presses as usual; the staff roll runs ~F8300-F19000 (about 3 min): columns of role + names
  scrolling up over stills, then on black; afterwards the game goes on to a debrief. captures/credits_roll.png.
- Staff roll engine (tools/endcredits.py): roll counter word $8012AB84 (+1 a frame, 0..$36B0); HARA2 +$8BC
  jal -> LOADSTUB $801B7528 (in libgpu's "GPU timeout" message) -> loads file number $40F (empty overlay table
  entry $801EA8D8, pointed at sectors after the last file by build_disc "@ADDR") to $800A98A0, then CINIT sets
  VARS. Picture at VRAM (448,480), CLUT (448,504). Letterbox = two GsSortBoxFill at priority 0: caption is linked
  after the last item of the list (walk to the closing packet $801EBE80).
- Movies: entries 0-15 = story clips (moviesubs.entries()), 16 = opening M8 (22 spoken lines + song; see the end).
  MP_MOVIETEST=k (test only) plays clip k in the opening's slot.
- V.XA re-check with 3 models (2026-12-08, work/audio/vxa_unmatched.tsv): the only speech without a picture line
  is exactly the never-played clips 253 (ch22 "dragon-bird special"), 254 (ch2 Yang), 255 (ch5), 257 (ch0 Lucy),
  258 (ch26): the cut Isamu/Yang/Lucy scene. Every played story clip has its (translated) picture line.

## Opening movie M8: speech and live overlay (2026-12-22)
- M8 is NOT only a song: dialogue at 0:05-1:27 (the windmill hill scene) and 3:18-4:12 (the YF-19/YF-21 fight), the
  song between them. Transcribed with Whisper v2/v3/turbo (work/audio/m8); English = script/movies.json "M8_a2".
- 320x240 full screen, 24-bit, x 0: no black strip. moviesubs.py copies the outlined letters into each decoded
  16-px MDEC strip just before LoadImage (OVERLAY), so they lie over the picture; M8.STR itself is unchanged.
  Lines at y 190-221. Told apart from story clips by first strip x = 0 (DECENV + $18).
- Largest M8 frame after VLC decoding: 52,608 bytes, far below our areas at the tops of the VLC buffers.
