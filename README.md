# Today's News in One Image — Monday 7 December 2026

[![Bounty](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![Rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/ahmed1813544/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![Reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/ahmed1813544/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)

A program that draws a newspaper-style front page summing up the world news
of **Monday 7 December 2026** in a single image — one clear lead story, then
smaller stories grouped so the whole page reads in one glance. Every story
carries a short headline, a sentence or two of sourced fact, and its source
and date named on the page.

## The page

- **Lead story:** Thailand launches air strikes on Cambodia as the border war
  flares again (Reuters / BBC, 7 Dec 2026).
- **Also on the page:** Venezuela's Rodriguez calls for an end to violence
  (AFP), Le Pen meets Meloni in Rome (AFP), a US admiral on China's
  "brazen" space test (Reuters), a strike putting Chernobyl at risk
  (NZ Herald), Trump doubting the Netflix–Warner Bros deal (NZ Herald),
  and the EU backing migrant "return hubs" (NZ Herald).
- **In brief:** Gaza truce phase two, Gambia's election, Lula back at work,
  and the Reko Diq toll — the Pakistan attack of 4–5 Dec, clearly labelled
  with its date.

## How it works

`main.py` is pure Python 3.13 standard library — no network, no packages, no
external files. It draws the page with a hand-made 5×7 bitmap font and a tiny
software rasteriser (rectangles, lines, circles, polygons), then encodes the
PNG by hand with `zlib` + `struct`. The output is fully deterministic: two
runs write byte-identical files.

## Run it

```sh
python3 main.py
# writes /output/entry.png (1024x1024, well under the 1 MiB cap)
```

## Entry

This repository is the entry for the make.fun bounty
[Today's News in One Image: sum up Monday 7 December 2026 in a single picture](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202).
