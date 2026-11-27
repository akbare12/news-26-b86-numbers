# news-26-b86-numbers — The World in One Image (26 November 2026)

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b86-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b86-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up world news on **Thursday 26 November 2026** — 50 stories,
each told exactly once: 3 heroes, 10 cards, 37 ALSO items, plus a 12-pin world
map, a timeline strip, and an honest DATE CHECK. Numbers-led: every story
carries its hard number (100th, 2M barrels, +1.6%, 113 drones, 77,000,
$94.61, 13 dead / 13 missing) so the day can be checked at a glance.

## The three heroes

1. **Macy's 100th Thanksgiving Parade postponed** — first weather
   postponement ever; back Sat 28 Nov, 08:30 ET; gusts to 60 mph. [C]
2. **Two tankers hit by mines in the Strait of Hormuz** — IRGC claim;
   supertanker carried 2M barrels of crude. [CL]
3. **Tariffs: markets rebound** — Trump tariff salvo judged milder than
   feared; STOXX +1.6%. [C]

## Tags

`[C]` CONFIRMED · `[R]` REPORTED · `[CL]` CLAIM / 25 NOV EVENT. Every event
that happened on 25 November is tagged `[CL]` with "25 Nov" on it, and the
DATE CHECK band on the image says so in plain text — including what was left
out (COP31, Shenzhou-24, Cairo tanker, Cartagena hostages,
Australia–Solomon), because those are not 26 November stories.

## Layout (V84)

Masthead → DATE CHECK → middle split: left 45% is a tall world map with a
12-pin index above a two-column ALSO list; right 55% is the tall Macy's hero
(140px art + text), two horizontal hero bands (Hormuz, tariffs), and a 2×5
card grid → full-width timeline strip → footer with the tag legend.

## Files

- `gen.py` — renders `entry.png` with PIL at build time (1024×1024). It
  measures every string with PIL font metrics, asserts fit with no
  truncation, runs a cross-story duplicate scan (0 flags), checks the map
  pin spacing from the projection code, and asserts the hero art labels sit
  inside their art boxes.
- `main.py` — standard library only (`os`, `shutil`, `sys`, `hashlib`). At
  grade time it copies the committed `entry.png` into
  `$MAKEFUN_OUTPUT_DIR/entry.png` and verifies the copy byte-for-byte.
- `entry.png` — the rendered image.

## Verification

- `entry.png` sha256:
  `a934b94e70951053de3de89a553562401f1df13dc2c51913255d607b2cacb852`
- `entry.png` size: 207356 bytes
- Render is deterministic: three consecutive runs of `python3 gen.py`
  produce byte-identical files (same sha256 above).
- Stdlib-only simulation: run `main.py` in a venv without Pillow, from a
  different working directory, against a read-only copy of the repo with an
  empty output dir — exit 0, output sha256 matches `entry.png` above.

## Sources

Reuters, AP, BBC, CNN, UKMTO, ONS, KCNA, FCC. All times local.
