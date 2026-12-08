# Translation brief (picture text) - for helpers and for reference

Game: *Macross Plus - Game Edition* (PS1, 2000). Follows the 1994 OVA *Macross Plus*: test pilots Isamu Dyson
(YF-19, Shinsei Industries) and Guld Goa Bowman (YF-21, General Galaxy) compete in the Project Super Nova fly-off
on planet Eden; the project is cancelled in favour of the unmanned Ghost X-9. Work folder: the project folder.
Only write your own `script\en\X.tsv` file. No git, no emulators, no disc builds, don't touch other files.

## Input
`work\lines\story_ja.txt` (post-mission debrief scenes, one `## FILE` block per scene) and
`work\lines\launch_ja.txt` (launch scenes in the hangar). Each line: `TIM:ROW<TAB>Japanese`. One row = one
picture line. Every line is spoken (voiced), and the picture is its subtitle.

- Debrief scenes (H0/T04-T27): each file is a short conversation after a test flight, usually in several
  versions for good / average / bad results, one after another in the file. Rows run in order through the
  file (TIM 0 rows 0-9, then TIM 1 ...).
- Launch scenes: rows are shown one at a time, or two consecutive rows together when the Japanese sentence
  runs on to the next row (no punctuation at the end of the first).

## Output
`script\en\X.tsv`, UTF-8, one line per Japanese line: `FILE<TAB>TIM:ROW<TAB>English` (FILE as in the `##`
header, e.g. `H0/T05.BIN`). Lines starting with # are comments.

**Keep the rows.** A sentence that runs over two Japanese rows is split over the same two rows in English
(natural break). Never move text between unrelated rows, never leave a row empty that has Japanese.

## Fit rules (run `python -X utf8 tools\fitcheck.py script\en\X.tsv` and fix every problem)
- Each row has a pixel limit: debrief rows 195 px (about 32 letters - they show in a dialogue box), launch
  rows 250 px (about 42 letters). Rephrase
  rather than overflow. The checker measures the real font.
- Only these characters: A-Z a-z 0-9 space . , ' " ! ? - : ; ( ) % & /. Write "..." for 『……』 pauses (no
  ellipsis character), plain quotes for 『』「」, no em dash, no accents, no curly quotes.

## Names and terms (the user's decision: English spellings of the Macross Plus OVA)
- Isamu Dyson (イサム, ダイソン中尉 = Lieutenant Dyson / Lt. Dyson), Guld Goa Bowman (ガルド; ボーマン主任 / ガルド主任 =
  "Chief Bowman" / "Chief Guld" - he is General Galaxy's chief test pilot; ボーマンくん from Millard = "Bowman"),
  Myung Fang Lone (ミュン), Sharon Apple (シャロン), Lucy Macmillan (ルーシー), Yang Neumann (ヤン),
  Colonel Millard Johnson (ミラード大佐 = Colonel Millard), Marge Gueldoa (マージ).
- YF-19, YF-21, Ghost X-9 (ゴーストＸ－９), Shinsei Industries (新星インダストリー), General Galaxy
  (ゼネラル・ギャラクシー), Zentradi (ゼントラーディ), Project Super Nova, the BDI system / brainwave control
  (脳波コントロール), U.N. Forces (統合軍), New Edwards Base, Eden, Earth, Macross City, valkyrie / variable fighter
  (可変戦闘機), fold (フォールド), virtual idol (バーチャアイドル), AI, bio-chip (バイオチップ).
- 演習 = the exercise / test flight; 機体データ = the plane's data; シンクロ = sync; 主任 = Chief.
- Keep each character's voice: Isamu cocky and casual ("Hey", "No way"), Guld formal and proud, Millard calm
  and fatherly, Lucy brisk and professional, Yang a sarcastic young genius (calls the YF-19 "my YF-19").
  Natural, concise, 1990s anime-dub English.

## When done
Run the checker until it reports 0 problems for your file. Report: lines translated, and any lines you were
unsure of (FILE TIM:ROW, Japanese, your choice) - keep it short.
