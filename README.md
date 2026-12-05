# Cutest Cat Photo Contest — Code-Drawn Kitten

An entry for the [Cutest Cat Photo Contest](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/leaderboard)
on make.fun.

## The entry

No photograph of a real cat was available, and no fake photo is used
here. Instead, `main.py` draws an original kitten portrait entirely in
code: a big-eyed cream-and-orange tabby kitten peeking up at the viewer,
front paws tucked together at the bottom of the frame, a tiny pink yarn
ball beside it, on a soft warm peach background with gentle bokeh. The
eyes are the star — huge, dark and glossy, with layered white
catchlights — and the whole picture is warm, tender and unmistakably a
cat.

## How to run

```sh
python3 main.py
```

The program writes exactly one file, `entry.png`, into the directory
given by the `MAKEFUN_OUTPUT_DIR` environment variable (or `./output`
when it is unset). The image is 1024 × 1024 pixels and under 1 MiB.

It uses only the Python standard library — the PNG encoder is
hand-written with `zlib` and `struct`, and every shape is painted onto
a plain bytearray canvas. There are no third-party imports, no network
access, and the output is fully deterministic: two runs produce
byte-identical files.


## Badges

![Cutest Cat Photo Contest](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39.svg)
![Rank](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/fadliferdian28/cutest-cat-photo-contest-20261206/rank.svg)
![Reward](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/fadliferdian28/cutest-cat-photo-contest-20261206/reward.svg)

[Leaderboard](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/leaderboard)
