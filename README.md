# Cat Secretly Running a Christmas Bakery

![make.fun](https://make.fun/badge/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf.svg)
![rank](https://make.fun/badge/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf/15315980484c-lgtm/cat-bakery-makefun/rank.svg)
![reward](https://make.fun/badge/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf/15315980484c-lgtm/cat-bakery-makefun/reward.svg)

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
