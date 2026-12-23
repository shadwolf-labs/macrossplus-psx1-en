# Decisions taken without the user

Decisions made while working unattended, each with how to reverse it. Decisions the user made are in docs/PLAN.md.

| Date | Decision | Why | How to reverse |
|---|---|---|---|
| 2026-12-07 | Emulators, BIOS, ffmpeg, Whisper used from ../Space Griffon/tools/ext and ../SubtitleEdit, not copied | as in the Yamato projects | tools/paths.py |
| 2026-12-07 | English letters in text pictures: DejaVu Sans Bold 10 px, 1-bit, white with a 1-px dark outline (same colours as the Japanese) | matches the original stroke weight; ~42 letters per 256-px row | font() in tools/subpic.py |
| 2026-12-07 | 主任 (Guld's title in the launch scene) = "Chief" | he is the project's lead test pilot | script/en/sortie.json |

## 2026-12-07 Debrief rows shortened to fit the dialogue box
The debrief pictures are shown in a box that only has room for ~195 px (the Japanese rows are at most 200 px),
not the 250 px the pictures allow. 32 English rows were shortened (e.g. "Please look at the screen.").
Reverse: raise MAXW_STORY in tools/fitcheck.py and restore the longer lines from git history (commit before this).

## 2026-12-07 Review jumps by "jump discs"
Like Yamato: test-only discs (insert.py NAME --debrief K) where NEW GAME goes to debrief scene K, skipping missions.
Never part of the release. Reverse: just don't build them.

## 2026-12-07 Boot screens and title
- Publisher card: "Published by SHOEISHA" / "Distributed by" + the Takara logo kept as it is (a logo, like the
  Shoeisha "SE" logo before it). Reverse: drop card() from tools/prologue.py.
- Title copyright: "(c) 1994 BIG WEST/Macross Production Committee", "(c) 2000 BIG WEST", the existing "Program ..."
  line redrawn in the same font, and "Translation by shadwolf-labs", 4 small rows in the original picture size
  (the title file cannot grow). Reverse: remove title.files() from tools/insert.py.
- 2026-12-07 user review: the katakana Takara logo on the card is replaced by "TAKARA" (same style as SHOEISHA).
- 2026-12-08 Movie subtitles go in the black strip below the picture (y 198-239), white text, 2 lines max,
  never over the anime. Reverse: tools/moviesubs.py (YS, X0) or drop moviesubs from tools/insert.py.
- 2026-12-08 Memory card messages: plain literal English, "Yes"/"No" at the Japanese words' positions.
- 2026-12-08 Pure grunts/shouts in voice samples get no subtitle.
- 2026-12-08 "GULD GOA BOMAN" (game's own English, pilot spec sheet) left unchanged pending the user.

## 2026-12-08 Voice subtitles: place and look
- Mission voices: outlined white text (DejaVu 8 px), centred, y 166-188 (above weapon list / armour bars), no box
  (over the 3D scene, no game text there). Menu callouts (S00): same text on a black box, because it lies over the
  menu's own text. Reverse: voicesubs.py SX/SY, block(box=...).
- Each line shows for the sample's length + 0.4 s (at least 1.25 s), or until the next line of that bank.
- The menu callouts are background chatter (several per second at times): every one gets a subtitle; the next
  one replaces the previous. Reverse: remove S00 lines from script/en/voices.tsv.
- 480-line screens (start menu, pilot select, story debriefs): the voice-subtitle picture is drawn at double
  height (not squashed) at the bottom of the screen (y 432-476): below / inside the lower empty part of the
  debrief dialogue box, over decoration on the menus. 240-line screens (missions): unchanged. Reverse:
  voicesubs.py DA_Y (YBOT2).

## 2026-12-08 Staff roll (ending)
- English as caption cards in the black bar under the roll (y 432-476, black box, same small font as the voice
  subtitles); the Japanese roll itself is untouched (its names are packed kanji strips: English cannot replace
  them in place). Each card follows the roll's own frame counter, so it stays in step at any CD speed.
  Reverse: remove endcredits.files() from tools/insert.py.
- Long name lists (key animation, in-between check, backgrounds, camera operators, CG staff, production
  assistants, research cooperation ...) get the role only, as in Yamato Game 2. Main staff and the cast are named.
- Name spellings: the OVA's own English credits (Macross Compendium) where they exist (e.g. Katsufumi Haryu,
  Mitsunori Kataama, MASAYUKI); else our reading of the kanji. Deviations from the Compendium: Concert animation
  森本晃司 = Koji Morimoto (Compendium "Mitsushi"), editor 掛須秀一 = Shuichi Kakesu (Compendium "Hideichi
  Kakematsu"). Game staff readings (R Co. / Hiroyuki Otsuki, Toshio Inomata, Takahiro Uchiyama, Takahiro Hara,
  Juichi Niibori, Atsuhiro Hirosawa, Takeshi Takenaka ...) are our readings and could be wrong: the user may
  correct any of them in tools/endcredits.py CARDS.
- English already on the roll (music crew, song titles) gets an empty card.
- Where the block lives: its own sectors in the free space at the end of the data track, registered as the
  unused file number $40F; a 56-byte loader in the program (in libgpu's "GPU timeout" message, printed only if
  the GPU hangs) loads it after HARA2 handles T37. Reverse: as above.

## 2026-12-08 GULD GOA BOMAN -> BOWMAN (user decision)
- The only occurrence: the pilot spec sheet picture H0/T00 $5B228, shown on the Story mode GULD PLAY screen.
  tools/bowman.py: W = the sheet's own M upside down (the font has no W); the screen edge cuts the name at x 83,
  so five letters lose one of their two identical stroke columns to fit. Seen on screen: captures/bowman_onscreen.png.
  Reverse: remove the bowman lines from tools/insert.py files().

## 2026-12-08 Staff roll: every name (user request "all staff role names translated")
- Every role on the roll now has all its names (tools/endcredits.py CARDS). Long lists are split into 2-line
  cards ("Role: names...") shown one after another; each card stays up at least 0.5 s + 0.7 frame per letter,
  so in the busiest stretch (Key Animation -> CG, roll ~4500-6600) the captions run up to ~11 s behind the
  Japanese and catch up in the English-only music credits. Faster = more in sync but harder to read:
  BASE / PERCHAR in endcredits.py.
- Spellings: ANN's Macross Plus (OAV) staff list for the OVA names (Compendium spellings kept where already used:
  Katsufumi Haryu, Koji Morimoto, Shuichi Kakesu); game staff and names not on ANN = our readings (see
  progress.md for the uncertain ones). Corrections: "Graphic Data" -> Graphic Chief, Atsuhiro -> Toshihiro
  Hirosawa; CG has a name (Yoshito Kuwa); backgrounds split by studio at their own headings.

## 2026-12-08 Movie subtitles moved up (user: "subtitles are cut off at the bottom of the screen")
- Story clips: the picture is drawn at y 12 instead of 28 (movie table entries 0-15), the MACROSS PLUS logo under
  it moved up by the same 16 lines, and the English lines at y 190/207 (were 202/220). The text now ends at line
  ~223 of 240, inside what a TV / DuckStation shows. Reverse: PICY = 28 and YS = (202, 220) in tools/moviesubs.py.

## 2026-12-08 Staff roll captions moved up; debrief subtitles left where they are
- Staff roll captions end at line 444 of 480 (were 476), in the black band under the roll picture
  (endcredits.py YBOT2). Reverse: remove YBOT2 from the c.update in endcredits.block().
- Debrief / menu voice subtitles: also end at 476 of 480, but moving them up makes the black box cover the game's
  third dialogue row (tried, captures/j04d). Left as is until the user checks test_j04d in DuckStation.

## 2026-12-08 Subtitles on 480-line screens (menus, debriefs) moved inside what a TV shows
- Measured in the user's DuckStation (START MENU screenshot): lines ~14-466 of 480 are visible. Menu / pilot
  screen subtitles now end at line 460 (were 476): voicesubs.py YBOT2 = -(2 * TH + 20).
- Story debriefs (mode byte $801F3B62 = 4): the dialogue box fills the bottom, so the radio-chatter subtitles go
  to the top of the screen (lines 24-68, over the frame decoration; user agreed they can't go up at the bottom).
  Reverse: remove the 6 lines after "addiu t8, t7, YBOT2" in voicesubs.py BLOCK; YBOT2 back to -(2 * TH + 4).

## 2026-12-22 Intro movie subtitles
- The intro (M8) fills the screen, so its English lies over the picture (user: "laid over the videos (not within
  them)"): white letters, black outline, lines at y 190-221. The song in the middle has no subtitles (standing rule).
  Reverse: remove "M8_a2" from script/movies.json; position = OVY in tools/moviesubs.py.
- tools/redux/drive.lua: test runs ignore the user's real controller / keyboard and are muted. Reverse: remove the
  PCSX.settings lines.
