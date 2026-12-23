# Review log

Your feedback on each review, newest last.

## 2026-12-07 - Guld launch 1 (I/SORTIEG1), test_t3
- User: "Link rate at 82%" reads as "b2%". Cause: DejaVu Bold 10 draws 8 like B at 1-bit. Fix: hand-drawn
  pixel digits 0-9 for the small launch text (subpic.DIGITS). Checked in Redux on test_t4 (captures/t4g/z82.png).
- User: the boot screens (publisher card, prologue crawl) are still Japanese and the shadwolf-labs credit is
  missing -> done next (phase 7 moved ahead of the movie subtitles).

## 2026-12-07 - Boot screens (test_j04b)
- User: "Distributed by" still shows Japanese (the katakana Takara logo) -> replaced by "TAKARA". Built into
  test_t9 / test_j04c, not yet seen on screen (user: no rebuild needed just for that).
- User asked whether the movies are still Japanese: yes, movie subtitles are the next phase.

## 2026-12-08 Subtitle position (user, DuckStation)
- Menus, pilot screen and story debriefs after the fix (test_j04e): "in much better shape now. looks good."
- M7_a0 2:17 (user, by ear): Isamu says "omae to baka yatteru..." -> "I don't have time to fool around with you!"
  (user's choice, from the Manga Video translation). Added (136.8-139.7 s), seen on screen (captures/m7c).
- M1_a0 0:47-0:51 (user, by ear): two speakers -> "I don't know what you're talking about!" / "Don't play dumb!"
  (Manga Video lines, user's choice). Added (47.0-48.9, 49.0-50.8 s), seen on screen (captures/m1c).
- User: "Know-how" (mishearing of 脳波) -> "Brain wave(s)" by context. M0_a0 two lines; no other place. Seen on
  screen (captures/vs11).

## 2026-12-22 Intro movie (user, test_vs12)
- User: "the intro isn't subtitled, we need subtitles laid over the videos (not within them)". True: the intro was
  wrongly listed as only a song. 22 lines added over the picture (test_vs13). Wording reviewed: all fine, except "Don't interfere..." ->
  "Get away! How dare you..." (user). Seen on screen (test_vs14).
