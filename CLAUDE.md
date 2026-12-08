# Macross Plus - Game Edition PSX translation - project guide

English fan translation of the Japanese PlayStation game *Macross Plus - Game Edition* (SLPS-02791, Takara /
Shoeisha 2000). Translation only, not a port: it stays a PlayStation game, released as an xdelta patch. Done the
same way as the finished Yamato PSX translations (`..\Yamato PSX\`: Iscandar in the root, Saraba in `Game 2`,
Eiyuu no Kiseki in `Game 3`). Do NOT modify those projects; copy what we need.

## The user
- Not a programmer. Plain English, no jargon unless explained. Short reports; say clearly what you need from them.
- Decisions: give the options, what each means for the game, and a recommendation with reasons.
- Never claim something works without proof: check in the emulator (screenshots, recordings, memory checks),
  say how it was checked, and what is confirmed vs assumed.
- Ask before deleting or discarding anything, except: once a new test disc is confirmed good, delete the older
  test discs (test_*/) it replaces.

## Ground rules
- Never modify the original .bin/.cue (in this folder). Every test disc is a new copy.
- Only translation-related changes to the game.
- Must work on a real PlayStation and at different CD speeds: no emulator-only tricks; respect timing and memory
  limits.
- Names: the English spellings of the Macross Plus OVA (Isamu Dyson, Guld Goa Bowman, Myung Fang Lone, Sharon
  Apple, Lucy Macmillan, Marge Gueldoa, Millard, Zentradi ...). Decisions: docs/PLAN.md.
- "Translation by shadwolf-labs" on the title screen.
- Subtitle all voiced speech (movies and in-game voice), not song lyrics, no title card for songs. If our text
  overlaps the game's own text, put a black box behind ours rather than moving it. Staff credits: English on a
  black box over the Japanese, as in Yamato.
- Whole script in script/Macross_script.xlsx (Japanese, English, where it's used) - not in git (holds game text).
- Git: user shadwolf-labs, email 344594856+shadwolf-labs@users.noreply.github.com. Commit after each working step.
  Disc files and anything extracted from them (work/, captures/, test discs, states) stay out of git.
- Release: xdelta patch against the Redump .bin, public repo github.com/shadwolf-labs/macrossplus-psx1-en, README
  with title-screen screenshots, v1.0 - only when the user says the game is done.
- Reviews: at most two scenes at a time; a whole group's pending changes reviewed together; jumps or save states
  (test builds only) for each scene; cutscenes first, then gameplay; log feedback in REVIEW_LOG.md.

## Every task
- At the end of every task, update docs/progress.md (finished, learned, didn't work, next step) without being asked.
- Working unattended: don't stop to ask. Take the option most consistent with docs/PLAN.md and the user's
  decisions, log it in docs/DECISIONS.md with how to reverse it, note anything only the user can decide in
  docs/progress.md, and move on.

## Folder layout
- `NOTES.md` - technical findings (formats, addresses, how things work). Read first.
- `docs/PLAN.md` phases and decisions; `docs/progress.md`; `docs/DECISIONS.md`; `REVIEW_LOG.md`.
- `tools/` - our tools (Python 3 + Lua), copied from the Yamato projects and adapted. `tools/paths.py`: emulators etc.
  (shared from ..\Space Griffon\tools\ext) and the disc. `tools/redux.py` + `tools/redux/` scripted PCSX-Redux runs.
  `tools/disc.py` extract, `tools/build_disc.py` test discs, `tools/subpic.py` redraw text pictures.
- `script/en/` - the English. Not in git: `work/disc` (all disc files), `work/audio`, `captures/`, test discs.
- Run Python as `python -X utf8 -I tools/X.py`; tools that use Pillow run without -I. Redux needs `--bios us`.
