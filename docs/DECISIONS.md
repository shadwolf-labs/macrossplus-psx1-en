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
