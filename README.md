# Macross Plus - Game Edition (PlayStation) — English Translation

An English fan translation of *Macross Plus - Game Edition* (マクロスプラス －ゲームエディション－,
Takara / Shoeisha, 2000, SLPS-02791) for the Sony PlayStation, by **shadwolf-labs**.

**Platform:** PlayStation (PS1 / PSX).

**Current version: 1.0.2** (22 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![The title screen](screenshots/title.png)
![A story movie with English subtitles](screenshots/movie_subtitles.png)

![A launch scene](screenshots/launch_scene.png)
![A mission with its radio voices subtitled](screenshots/mission_voice.png)

![The Story mode pilot screen](screenshots/pilot_screen.png)
![A debrief](screenshots/debrief.png)

![The staff roll](screenshots/staff_roll.png)

## Translated

- All story dialogue: the launch scenes and the debriefs after each mission, for both pilots (Guld and Isamu)
- English subtitles for all the voiced story movies (scenes from the Macross Plus OVA); songs are not subtitled
- English subtitles for the spoken scenes in the intro movie, laid over the picture
- Subtitles for the spoken lines during missions and the control-room voices on the menus and debriefs (the
  original game shows no text for these)
- The prologue text, the publisher card, the memory-card messages and the title screen (with a credit line)
- The pilot sheet on the Story mode screen now reads "GULD GOA BOWMAN"
- The ending's staff roll: every name under every role, in English on a black box over the Japanese, timed to
  the roll

The menus were already in English in the original game.

Names follow the English versions of the Macross Plus OVA (Isamu Dyson, Guld Goa Bowman, Myung Fang Lone,
Sharon Apple, Lucy Macmillan, Millard Johnson, Zentradi ...).

## Patching

Only Track 1 (the data track) is patched. Track 2 (the CD audio) and the `.cue` stay as they are.

| Your copy (Redump) | Patch |
|---|---|
| `Macross Plus - Game Edition (Japan) (Track 1).bin` (SLPS-02791) | `Macross.Plus.-.Game.Edition.Japan.Track.1.English.1.0.2.xdelta` |

Apply the patch to the Track 1 `.bin` with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or
another xdelta patcher. Keep the patched file's name as `Macross Plus - Game Edition (Japan) (Track 1).bin`
(or edit the `.cue` to match), next to the original Track 2 `.bin` and the `.cue`.
The patch refuses a file that is not the right dump. Tested with Delta Patcher 3.1.6.

Checksums before patching (Redump):

| File | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| Track 1 | 556,344,432 | 911FA64F | 26d76787dffb32e527b6c4a56fcc972c | a9136ee6ed051f6115a67326cf17d0014883bf89 |
| Track 2 | 41,677,440 | BC1525A7 | b08c35f110bc7ce47a72fbbdaef9d73b | 4a18c80ec166d10b6fefc33be6580539361e3ee3 |

Track 1 after patching:

| File | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| Track 1 (English 1.0.2) | 556,344,432 | 9F372D2C | 3dfc2be18a8eb14caf65963aa2c1e6e1 | b91db8a7e081471eb4d33349c40db49469f4cdd5 |

The patched game is meant to run on a real PlayStation; it was tested in PCSX-Redux and DuckStation.

## Known limitations

- Some staff names in the ending are our readings of the Japanese where no English credits list exists.
- The staff roll has more names than can be read at its speed in a few places; there the English cards run a
  few seconds behind the Japanese and then catch up.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow).
No game data is included in this repository. Put the Redump `.bin`/`.cue` in the project folder, extract the
disc files to `work/disc/` with `tools/disc.py`, then `python -X utf8 tools/insert.py NAME` writes `test_NAME/`,
and `python -X utf8 tools/release.py VERSION` makes the patch. [`NOTES.md`](NOTES.md) describes the game's
formats and the techniques used.

## Credits

Translation and hacking: shadwolf-labs.
Fonts: Cabin Condensed (SIL Open Font License, `tools/fonts/LICENSE_CABIN_OFL.txt`) and DejaVu
(`tools/fonts/LICENSE_DEJAVU`).
*Macross Plus* © 1994 Big West / Macross Plus Production Committee; *Macross Plus - Game Edition* © 2000 Big
West, program © 2000 Shoeisha. This is an unofficial fan project, not affiliated with the rights holders. Please
own the original game.

## Version history

- **1.0.2** (2026-12-22): the spoken scenes in the intro movie now have English subtitles.
- **1.0.1** (2026-12-08): the English staff-roll captions now show on DuckStation and real hardware (in 1.0
  they appeared only in some emulators), a little lower so a TV does not cut them off.
- **1.0** (2026-12-08): first release.
