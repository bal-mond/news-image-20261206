# The World Today — Sunday 6 December 2026

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/bal-mond/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/bal-mond/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

A newspaper front page summing up the world's news of **Sunday 6 December 2026**:
32 dated, sourced stories from 6 continents, 13 pictured scenes, a world map
with the 12 pictured stories pinned, and a visible date check.

Entry for the [make.fun bounty "Sum up 6 December's world news in one image"](https://make.fun/bounty/news-image-20261206) ($100, top 50 share the prize).

## How it works

`main.py` (Python 3.13, standard library only — no network, no third-party
packages, no fonts on disk) draws the whole 1024×1024 front page itself:
an embedded 5×7 bitmap font for the text, hand-drawn pictograms for the
scenes, a simplified world map, and a hand-rolled PNG encoder (zlib).
The program is fully deterministic — run it twice and both runs write
identical bytes to `/output/entry.png`.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png (1024x1024, ~30 KB, well under the 1 MiB cap)
```

## Contents

- `main.py` — the entrypoint; draws the poster and writes `entry.png`
- `LICENSE` — MIT
- `.makefun/owner.json` — wallet claim file for this entry
