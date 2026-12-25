# Cat Secretly Running a Christmas Bakery

[![make.fun · u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf](https://make.fun/badge/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf.svg)](https://make.fun/bounty/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf)
[![rank](https://make.fun/badge/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf/15315980484c-lgtm/cat-bakery-makefun/rank.svg)](https://make.fun/bounty/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf)
[![reward](https://make.fun/badge/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf/15315980484c-lgtm/cat-bakery-makefun/reward.svg)](https://make.fun/bounty/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf)

A pure-Python (standard library only) procedural illustration: late at night,
with nobody around, a cat in a tiny apron and chef hat stands on a stool
kneading dough in a warm Christmas bakery — brick oven glowing, shelves of
bread and gingerbread, garlands and lights, a small tree, flour-dusted
counters with paw prints, and a moonlit window.

The program writes one original picture: a 1024×1024 PNG, at most 1 MiB,
to `/output/entry.png` (and `entry.png` beside the script). No external
assets and no readable text in the image — signs and tags are blank shapes.

## Run

```sh
python3 main.py
```

## Test

```sh
python3 -m unittest test_main -v
```

Tests check the PNG signature, the IHDR dimensions (1024×1024), the
1 MiB size gate, and that `main()` writes `entry.png`.

## License

MIT — see [LICENSE](LICENSE).
