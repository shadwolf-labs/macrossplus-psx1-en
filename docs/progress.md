# Progress

## 2026-12-07 - Start: survey and phase 1
- Read the Yamato PSX projects' docs and copied the tools we need (disc, redux, paths, build_disc, cdsector, fonts).
- Survey (NOTES.md): every Japanese sentence is a picture; ~720 story lines, 8 launch scenes, prologue,
  publisher card, memory-card messages, credits. Menus/HUD already English. Movies M0-M7 = 16 voiced clips.
- Phase 1 done: rebuilt disc identical to the original (md5, both tracks); first English picture: Guld's launch
  subtitles (test_s2), checked on screen in Redux (captures/s2b).
- User decisions: OVA spellings, repo macrossplus-psx1-en, credits on a black box (docs/PLAN.md).

Not seen on screen yet: rows 0 ("Chief Guld."), 5 ("Roger."), 7-8 of the launch scene (between screenshots).
Next: phase 2 - cut every text picture into lines and build the script spreadsheet; work out how the story
dialogue sheets (24-px rows) are shown; scene jumps for review.

## 2026-12-07 - In-game voices
- V.XA = voices of the picture-text scenes (already subtitled by the game). In-mission voices = ~120 lines in the
  stage sound banks S07-S20, no text in the game (Practice 1 checked): new subtitles needed (PLAN phase 6).

## 2026-12-07 - Phase 2: script dump + first full translation of the picture text
- 734 distinct lines transcribed and checked against the voices; all 883 picture rows translated (3 helpers,
  docs/translation_brief.md, every row fits). test_t2 = all picture text in English; Guld's launch checked on screen.
- Spreadsheet script/Macross_script.xlsx: Debriefs, Launch, Movies (Whisper drafts), Mission voices (drafts).
- Unsure lines from translation (for the review): H0/T13 0:3 (sentence breaks off), H0/T15 1:7-2:0 (row order),
  かわいこちゃん = "baby" to the plane / "cutie" to Yang (T24, T25), 竜鳥 pun (T17 1:0-1:2), I/SORTIEI4 1:6 (dots row).
- Next: jumps to the debrief scenes (find the story-progress variable or the code that picks H0/Txx), then reviews.
- Found how the story picks scenes (NOTES.md "Story flow"); jump discs for debriefs work (j04 played in full).
- Debrief text box is narrower than the picture: limit now 195 px, 32 rows shortened, all 729 fit.
- Test discs: test_t3 (all picture text, review disc), test_j04 (jump to debrief T04). t2, j05 deleted.
- Next: first review (Guld launch 1 + debrief T04); then movie subtitles (phase 5).
- Review fix: launch-text digits hand-drawn (8 read as B). test_t4 replaces t3 (t3 still open in the user's emulator).
- Boot order seen (captures/boot2): Sony / PlayStation logos, Shoeisha logo, publisher card (JP), prologue crawl
  (JP), opening song movie, title. Next: publisher card + prologue crawl + title credit.
- Boot screens in English (publisher card, prologue crawl) and title screen copyright + "Translation by
  shadwolf-labs": test_t8 (checked in Redux: captures/t8crawl, t8full.png, t8copy.png). t3-t7 deleted.

## 2026-12-07/08 overnight (user away: "proceed as far as you can, be thorough")
Finished:
- Publisher card "Distributed by TAKARA" (user review) - seen on screen (captures/movboot s02100).
- Whole-disc picture scan (2,509 pictures): only the 3 memory-card sheets were still Japanese -> translated
  (tools/cardmsg.py, script/en/cardmsg.tsv); not yet seen on screen.
- Audio re-survey: music XA = songs only; XA padding is not audio; sound banks re-exported at the right speed
  (11,025 Hz, the first pass was double speed); 19 control-room callouts in S00 found (no text anywhere) and
  translated (script/en/voices.tsv); 204 unique mission voice lines (S07-S19; S20 = S07) being translated.
- Story voices (V.XA): 339/340 segments have a picture line; v05 9.8 s to check.
- Movie subtitle engine (tools/moviesubs.py): English in the black strip under the picture. First test froze
  (start-up code placed on the player's own variables) - fixed, retesting (test_mv2, dummy text).
Learned:
- Emulator runs need the GPU: they stall while Whisper runs (and another project's PCSX2/Whisper also uses it).
Next: confirm mv2 on screen; 3-model transcripts of movies; translate movies; voice-subtitle engine (hook the
sound key-on + draw a sprite each frame) for S00 callouts and mission voices; memory-card screen check.
For the user to decide: "GULD GOA BOMAN" on the original English pilot spec sheet - fix to BOWMAN or keep?
- Movie subtitles WORK: dummy lines seen under the picture in the first story movie (test_mv4, captures/mv4).
  The freeze was the game's own file table: the program keeps every file's position and size (it never reads
  the disc directory), so the enlarged MOVIE.BIN loaded short. tools/build_disc.py now updates that table for
  every file that moves or grows; a second table that zeroes each overlay's memory after loading was adjusted.
- Mission voices: found how they play (each exchange = a tiny sequence of 3 samples; confirmed: Guld's
  practice-1 line = S11_15..17). Voice-subtitle engine written (tools/voicesubs.py): a 250-byte stub in unused
  debug text of the program + a block (code, font, English) stored in each stage's sound bank, which the game
  keeps in memory during that stage. Disc builder repacks the sound banks at the end of the disc. Testing
  (test_vs1).
- S00 control-room callouts are background chatter inside two multi-channel sequences; scene not found yet.
- Mission voice subtitles WORK on screen (captures/voicesubs_first.png: Guld's practice 1, "The plane is in top
  condition." / "All that's left is for me to deliver results."). Bugs found and fixed on the way: a freeze
  (sprite linked after the graphics library's shared end packet), the sprite removed before it was drawn (two
  drawing lists a frame), and the position (this game draws relative to the screen centre).
  Clean disc test_vs3 being checked from boot.
Learned: drawing lists here run from the top slot down to org[0]; drawing offset = libgpu's DRAWENV copy at
$801EBDE4; the program's file table and the overlay clear table must follow any file change.
- Control-room callouts (start menu / pilot select) subtitled, black box behind them (captures/callouts_menu.png);
  test_vs5 checked from boot: callouts on the menus, voice lines in Guld's first practice mission. Older test
  discs vs3/vs4 deleted.
- Checked the one story voice line with no text (v05 9.8 s): it is voice clip 255, part of 6 clips (a short
  Isamu / Yang / Lucy scene) that no scene list in the game uses: never heard, no subtitle needed.
- Fixed the debrief jump discs for Isamu's scenes (16-27): before, they played Guld's script and voices with
  Isamu's text (white bars at the end). Checked on T22: correct portraits, rows and ending.
- Memory-card messages seen on screen in English (main menu LOAD: "Load the game? Yes / No", "There is no memory
  card in MEMORY CARD slot 1."): captures/cardmsg_onscreen.png. The other messages need a real card (not checked).
- The callouts also play on the story debrief screens: on all 480-line screens the subtitles are now double
  height at the bottom (captures/callouts_debrief.png, callouts_480.png). test_vs6 checked: menus, pilot select,
  first mission, debrief T22 (jump disc). vs5 deleted.
- Staff credits looked at: 12 sheets of packed name strips (overlay HARA2). Plan: English strip on a black box
  timed to the roll (as in Yamato 2); needs the roll's step counter and a jump to the ending. Not started.

## 2026-12-08 (overnight, continued)
Finished:
- Staff roll (ending): 119 English caption cards in the black bar under the roll, switched by the roll's own
  frame counter (tools/endcredits.py). Checked over the whole roll (test_end3, ending jump disc): each card
  appears while its Japanese heading scrolls up; the last one clears; nothing left on the debrief after.
  captures/credits_caption.png, credits_captions_sheet.png. Main staff and cast named; long lists = role only.
- Movie subtitles: all story clips translated (script/movies.json, 150 lines, no song lyrics). Checked on screen
  with clip M6_a1 (hangar / Ghost X-9 scene) played in the opening's slot of a test-only disc:
  captures/moviesubs_M6a1.png - every line in order and in time.
- Six more short voice lines confirmed by three models (Chief Guld! x2, Roger., What?, Hey!, Well then...).
- test_vs7 = current full test disc (everything so far); checked from boot to the first mission. vs6 deleted.
Learned:
- The ending draws its letterbox as two box fills at the front of its list: our caption must be linked after
  the list's last item, not after org[0], or the bars paint over it.
- Disc space: only ~113 free sectors at the end of the data track. Data that is not a disc file can go there via
  an unused entry of the program's file table ($40F) and the game's own loader.
Didn't work: appending the caption block to H1/T37 (no room to move a 300-sector file).
Next: story voices V.XA second model (running) -> compare with the dialogue pictures for any speech without
text; re-check the uncertain movie stretches (work/audio/movies_recheck.txt); review with the user.
For the user: game-staff name readings in the credits (tools/endcredits.py CARDS) are our readings of the
kanji - corrections welcome; "GULD GOA BOMAN" on the pilot spec sheet still pending.
Test discs: test_vs7 (full), test_end3 (TEST ONLY: jumps to the ending after the first movie), test_j04c (yours).
- Movie pictures scanned for burned-in text (every clip, both video channels, 1 frame a second, ffmpeg):
  no Japanese anywhere. Only English already in the picture (MACROSS PLUS logo, a CAUTION screen, MEDICAL
  kit, "Dedicated to you. Our future pioneers." at the end of M3). Nothing to redraw.
- Story voices (V.XA) re-checked with all 3 models: every clip the game plays has its picture line (already
  translated). The only extra speech is 5 clips no scene ever plays (a cut Isamu/Yang/Lucy scene) - no subtitles.
- Sound banks: all 25 transcribed by 3 models; besides the subtitled callouts (S00) and mission voices (S07-S20)
  only effects/breathing (models invent words on them).
- Menus checked on test_vs7 (main menu, Key Setting, Sound Volume, Movie Viewer): all English; the control-room
  callout subtitles show on every menu screen (captures/opt, snd, mov).
- Pause menu: just PAUSE (English), captures/pause/sheet.png.
- Uncertain movie stretches re-run on short cuts with 3 models: 7 short lines added (M2_a0 "N-no way...",
  "Don't play games with me...", M2_a1 "One more!", "Here it comes!", M3_a1 "Why...?", M5_a0 "Heh, this'll be
  fun! Bring it on!", M5_a1 "Isamu... is that you, Isamu?" - seen on screen, captures/mvt2/sheet.png).
  Still unclear (by ear, for review): M7_a0 ~136-140 s (two models: "お前とバカやってる…"); M1_a0 46-51 s.
- test_vs8 = current full test disc (boot to first mission checked, captures/vs8); vs7 deleted.
Next: user review (cutscenes first: movies, staff roll), then the decisions listed above.

## 2026-12-08 (user requests)
- BOMAN -> BOWMAN: the only place is the pilot sheet on the Story mode GULD PLAY screen; fixed and seen on
  screen (captures/bowman_onscreen.png). The font has no W, so W = the sheet's M upside down.
- Staff roll: all names under every role (was role only for long lists). Whole roll recorded and checked
  (captures/end10/cap00-04.png): every card readable, 2-line cards fit, last card clears. In the busiest part the
  captions run up to ~11 s behind the roll (too many names to read at the roll's speed), then catch up.
- Name readings to confirm (not in ANN's list, our reading of the kanji): Sonohiro Mizuhara (水原園博),
  Daka Ayakoji (綾公路妲華), Fumishi Saito (斉藤文史), Kunji Tanifuji (谷藤薫児), Sachio Shibata (柴田祐男),
  Airi Shingyo (真行愛理), Tadayuki Nukazuka (糠塚忠幸), Hideaki Maedomo (前塘英明), Yasushi Yatagai (谷田貝安志),
  Itaru Shiraishi (白石格), Tatsuya Takahashi (高橋達也), Akifumi Takahashi (高橋暁史), Yoshito Kuwa (桑良人), and all
  game staff names. Vol.1 animation director kept as MASAYUKI (to check against the roll).
- Unclear movie moments, test-only discs: test_m7a0 (clip M7_a0) and test_m1a0 (clip M1_a0) play the clip in
  place of the opening, ~1:35 after power-on (don't press anything). Moments: M7_a0 2:16-2:20 into the clip
  (~3:51-3:55 after power-on, right after the "Guld!" subtitle); M1_a0 0:46-0:51 (~2:21-2:26 after power-on).
- Test discs: test_vs9 (full, current), test_end4 (TEST ONLY: ending after the first movie), test_m7a0 and
  test_m1a0 (TEST ONLY), test_j04c (yours). vs8 and end3 deleted.
- Movie subtitles were cut off at the bottom in DuckStation (and would be on a TV): the clip picture, logo and
  English all moved up 16 lines; checked in PCSX-Redux on M7_a0 and a 2-line line in the boot movie. New discs:
  test_vs10 (full), test_m7b / test_m1b (movie checks, replace test_m7a0 / test_m1a0). test_end4 still has the old
  subtitle position (only used for the staff roll).
- Low-subtitle check (user): gameplay voice subtitles end at 188 of 240 (fine); movies fixed above; staff roll
  captions moved up (checked in Redux, test_end5 replaces test_end4); debrief voice subtitles are as low as the
  movies were, but moving them up covers the game's 3rd dialogue row -> user to check test_j04d in DuckStation.
- User: menu and debrief subtitles cut off in DuckStation. Fixed: menus up 16 lines, debriefs at the top of the
  screen (checked in Redux, captures/j04e). test_j04e replaces test_j04d; test_vs10 rebuilt.
- M7_a0 unclear spot settled by the user: Isamu's line added. test_m7c replaces test_m7b. M1_a0 spot: user checking.
- M1_a0 unclear spot settled by the user: two lines added. Both unclear movie spots are now done.
  test_m1c replaces test_m1b; test_vs10 rebuilt.
- "Know-how" -> "Brain wave control system" / "Brain waves, beta wave: flat" (M0_a0; only place). test_vs11 is the
  full disc now; test_vs10 to delete once DuckStation lets go of it.

## 2026-12-08 Release 1.0 (user: "the game is ready for 1.0 go ahead and publish")
- Track 1 checked against Redump (libretro mirror of the Redump DAT, redump.org itself unreachable): size, CRC,
  MD5, SHA-1 all match. tools/release.py (from Yamato) builds without test hooks, patches Track 1 only (Track 2
  unchanged), checks the patch reproduces the disc (= test_vs11). Patch 4.9 MB, work/release/.
- README (screenshots/ from Redux captures), pushed to github.com/shadwolf-labs/macrossplus-psx1-en, release v1.0.
- Not tried in Delta Patcher / xdelta3 (none on this PC); vcdiff.py is the Yamato one used for its releases.
- User's plan: later pass over the subtitles to match the Manga Video wording, then a full play-through.

## 2026-12-08 Staff roll captions missing on DuckStation (found by the user after the 1.0 release)
- Cause: the caption was linked after the last item of the draw list ($801EBE94, shared by both lists); the game
  rewrites that item right after GsDrawOt, before a real GPU has drawn that far. PCSX-Redux draws a list
  instantly, so it showed there only. Found with the user's DuckStation save state (RAM/VRAM read from the
  uncompressed .sav; edited copies loaded with -statefile). Fix: link after the two black bars, before the shared
  item. Captions now end at line 460. Checked: DuckStation (state with the new block) and Redux (whole roll,
  captures/end12). Lesson: check every new drawing hook in DuckStation too, not only Redux.
- 1.0.1 patch built (work/release) and applied with the real Delta Patcher (tools/deltapatcher_test.ps1, from
  Gatchaman): result identical (md5 241ce0ca...). Not yet published - waiting for the user.
- Cleanup (user request): deleted test_vs11, test_end6, test_m7c, test_m1c, test_j04e, captures/, old 1.0 files in
  work/release, temp files. Kept: test_vs12 (full disc = 1.0.1), test_end7 (staff roll check), test_j04c (user's),
  work/disc + work/tims + work/lines (needed to build), work/audio (movie audio/transcripts, for the Manga pass),
  work/release (1.0.1 patch). Asked the user about EBOOT.PBP (not ours) and test_j04c.
- 1.0.1 published (user: yes): github release v1.0.1 = staff-roll caption fix; downloaded asset md5 = local patch.
  EBOOT.PBP and test_j04c deleted (user). Test discs now: test_vs12 (full = 1.0.1), test_end7 (ending jump).

## 2026-12-22 Intro movie subtitles (found by the user; missing in 1.0 and 1.0.1)
- Finished: 22 spoken lines of the intro transcribed (Whisper v2/v3/turbo), translated, and drawn live over the
  full-screen picture (tools/moviesubs.py). test_vs13 = full disc with this. Checked in Redux: whole intro played,
  every line seen in time (captures/m8b), it ends at the expected frame; in DuckStation three lines seen, uncut, steady 15 fps (no slowdown); story movie M0_a0 unchanged.
- Learned: Redux test runs read the user's real controller (START skipped the movie in the first run): drive.lua now
  cuts it off. YM_SPEED=10 runs Redux about 4x faster than real time. Only one Whisper model at a time (user).
- User reviewed the wording ("Get away! How dare you..." at 3:36, rest fine) and asked for the release: 1.0.2.
  test_vs14 = full disc = 1.0.2 (md5 3dfc2be1...). Patch applied with the real Delta Patcher: identical.
- Didn't work: tools/deltapatcher_test.ps1 no longer sees the "Patch successfully applied!" box (it is now a child
  window) and waits; the patched copy was compared by hand.
- Next: Manga Video wording pass, full play-through (both still open).
- 1.0.2 published (github release v1.0.2; downloaded files = local). Cleanup (user request): deleted test_vs12, test_vs13,
  test_end7 (ending jump: insert.py NAME --ending rebuilds it), captures/, old patches. Kept: test_vs14 (= 1.0.2),
  work/disc, tims, lines, audio (needed to build / for the Manga pass), work/release (1.0.2).
