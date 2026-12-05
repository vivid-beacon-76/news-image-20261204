# The World in One Day — 4 December 2026

[![Competition](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![Rank](https://make.fun/badge/news-image-20261204/vivid-beacon-76/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![Reward](https://make.fun/badge/news-image-20261204/vivid-beacon-76/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

A small Python program that draws a single poster summing up the world news
of Friday 4 December 2026: the fatal blast at Russia's Sarov nuclear
research centre leads, with nine more stories from Europe, the Americas,
the Caribbean, the Middle East, climate, tech, history and money below it.

The picture is rendered from scratch with the Python standard library
alone — a hand-built 5x7 pixel font, a raster canvas and a PNG writer —
so it runs offline and produces exactly the same bytes every run.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

That writes `out/entry.png` (1024x1024, under 1 MiB).

Entered in the make.fun bounty
[Sum up 4 December's world news in one image](https://make.fun/bounty/news-image-20261204).
