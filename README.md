# Sum up 4 December's world news in one image

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/usahasampingan/news-image-4-dec/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/usahasampingan/news-image-4-dec/reward.svg)](https://make.fun/bounty/news-image-20261204)

Entry for the make.fun bounty
[Sum up 4 December's world news in one image](https://make.fun/bounty/news-image-20261204):
a program that draws one newspaper front page summing up Friday
4 December 2026's world news and writes it to `/output/entry.png`.

## What it does

`main.py` (Python 3 standard library only, no network) draws a
1024x1024 PNG newspaper front page — masthead naming the day
("FRIDAY, 4 DECEMBER 2026") and five story panels, each with a drawn
pictogram, a short headline and a two-line summary — and writes it to
`/output/entry.png`. The PNG encoder and the 5x7 bitmap font are
hand-written in the program, so the output is byte-identical on every
run with no external files or libraries.

The five stories (all from 4 December 2026):

1. **Gonzalez goes home** — exiled Venezuelan opposition leader
   Edmundo Gonzalez returns after two years, greeted by Machado.
2. **Kyiv under fire** — Russian strikes kill eight in Ukraine;
   Germany summons the Russian envoy and pledges more missiles.
3. **Nvidia chips smuggled** — CEO Jensen Huang tells the US Senate
   Nvidia AI chips were smuggled into China.
4. **Gaza force of 500** — about 500 international troops to deploy
   to Gaza within two months.
5. **EU cuts asylum plan** — EU states agree 30,000 relocations for
   2027, below the 35,000 proposed.

## Run

```sh
python3 main.py
# writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png)
```

## Bounty

- Competition: [Sum up 4 December's world news in one image](https://make.fun/bounty/news-image-20261204)
- Prize: $100 USDC, 50 places (1st $20, 2nd $12, 3rd $6, 4th–10th $2, 11th–50th $1.20)
- Deadline: Sun 6 Dec 2026 07:00 WIB (2026-12-06T00:00:00Z)
