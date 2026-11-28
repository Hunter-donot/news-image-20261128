# THE WORLD — 28 November 2026

[![news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Hunter-donot/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Hunter-donot/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

Entry for the [news-image-20261128 bounty on make.fun](https://make.fun/bounty/news-image-20261128):
sum up 28 November 2026's world news in one image.

`main.py` renders `entry.png` — a dense broadsheet front page titled
**THE WORLD**, 1024x1024 pixels: the top three stories of the day
(Taiwan votes and the nuclear referendum, the US disabling the Pacific
Archer in the Gulf of Oman, the blast near a school in Kunar), nine more
stories, and 24 one-line briefs from around the world. Black text on
off-white newsprint, Noto Serif Display / Noto Serif / DejaVu Sans.

## Run

```sh
python3 main.py
# writes entry.png (1024x1024 PNG, deterministic: two runs, same bytes)
```

No network needed at run time; the fonts it uses are bundled in `fonts/`.
