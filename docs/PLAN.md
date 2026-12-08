# Plan

Each phase ends with something you can see in the emulator (a test disc plus jumps or save states).
Test discs are always new copies; the original .bin/.cue is never changed.

## Phases
1. **Tooling: rebuilt disc identical; first English picture.** (done 2026-12-07: rebuilt disc = original md5;
   Guld's launch subtitles in English on test_s1.)
2. **Script dump**: every Japanese text picture cut into lines (file, picture, row), read into
   script/Macross_script.xlsx; the movie speech transcribed (Whisper) and checked.
3. **Launch scenes** (I\SORTIE*, 8 scenes) and **story dialogue** (H0\T04-T29, H1\T30-T35, ~720 lines), reviewed
   two scenes at a time.
4. **Jumps for review** (test discs only): open each story scene / movie directly.
5. **Movie subtitles**: find the movie player, draw English under the picture (16 voiced clips in M0-M7).
6. **In-mission voice subtitles** (user, 2026-12-07): ~120 spoken lines in the stage sound banks (S\S07-S20)
   have no text in the game; our code draws an English subtitle when such a sample plays.
7. **Other pictures**: prologue crawl, publisher card, memory-card messages, staff credits (black box), anything
   else found in the picture survey. "Translation by shadwolf-labs" on the title screen.
8. **Whole-game checks**: memory, 1x/2x CD speed, real-hardware rules, play-through of both stories.
9. **Release**: disc checked against Redump, xdelta patch, README with title-screen screenshots, public repo
   github.com/shadwolf-labs/macrossplus-psx1-en, v1.0 - when you say the game is done.

## Decisions made by the user (2026-12-07)
1. Names: English spellings from the Macross Plus OVA.
2. Release repository: https://github.com/shadwolf-labs/macrossplus-psx1-en (publish only when the user says so).
3. Staff credits: English on a black box over the Japanese, as in Yamato.
4. In-game spoken dialogue during missions gets subtitles too (user, 2026-12-07).
