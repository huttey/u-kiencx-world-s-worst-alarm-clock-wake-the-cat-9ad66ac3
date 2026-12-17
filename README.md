# World's Worst Alarm Clock: Wake the Cat

[![make.fun · u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/huttey/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/rank.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/huttey/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/reward.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

Bounty: https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3
Referral: https://make.fun/r/rsq9xkyh

## The scene

Caption-free, no text anywhere (the clock face has hands and tick marks only,
no numerals). An exhausted teal alarm clock — one eyelid drooping, the other
eye wide and horrified, sweat flying, bells ringing — blasts a red megaphone
straight at a huge orange cat sprawled on its bed at sunrise. A spent feather
dangles from its other hand; a spray bottle and fallen cymbals litter the rug.
The cat sleeps on, blissful, snore bubbles drifting, one paw clamped over its
ear — and its other paw stretched lazily across to press the big red snooze
button on top of the clock's head. The cat is defeating the clock without
ever waking up.

## How to run

Pure Python 3 standard library — no PIL, no network. `main.py` contains a
small hand-written rasterizer (ellipses, capsules, polygons, arcs) rendered
at 2x supersampling and a hand-written PNG encoder.

```sh
python3 main.py              # writes /output/entry.png (1024x1024, <=1 MiB)
python3 main.py out.png      # or pass a path for a local test render
```
