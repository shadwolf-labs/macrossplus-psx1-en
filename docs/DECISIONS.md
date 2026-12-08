# Decisions taken without the user

Decisions made while working unattended, each with how to reverse it. Decisions the user made are in docs/PLAN.md.

| Date | Decision | Why | How to reverse |
|---|---|---|---|
| 2026-12-07 | Emulators, BIOS, ffmpeg, Whisper used from ../Space Griffon/tools/ext and ../SubtitleEdit, not copied | as in the Yamato projects | tools/paths.py |
| 2026-12-07 | English letters in text pictures: DejaVu Sans Bold 10 px, 1-bit, white with a 1-px dark outline (same colours as the Japanese) | matches the original stroke weight; ~42 letters per 256-px row | font() in tools/subpic.py |
| 2026-12-07 | 主任 (Guld's title in the launch scene) = "Chief" | he is the project's lead test pilot | script/en/sortie.json |
