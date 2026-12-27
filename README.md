# vacuum-sock-standoff

[![make.fun · u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
[![rank](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/anemomonimo12-sys/vacuum-sock-standoff/rank.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
[![reward](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/anemomonimo12-sys/vacuum-sock-standoff/reward.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)

A wordless western high-noon standoff between a cowboy-hatted robot vacuum and one defiant sock on a living-room rug; `main.py` writes the image to `/output/entry.png`.

## Run it

```sh
python3 main.py
```

## Design

The whole joke is told without a single word: a round robot vacuum wearing a
cowboy hat squares off against one lone sock standing its ground on the rug,
bandana on, hands on hips, a bead of sweat on its brow. A tumbleweed of dust
and hair rolls between them, the side brush is drawn like a gunslinger's hand
hovering over a holster, and long high-noon shadows stretch across the rug
while warm window light rakes in from the blinds. The bundled `entry.png`
(1024×1024, under the 1 MiB gate) is copied to `/output/entry.png` by
`main.py`, which validates the PNG magic, IHDR dimensions and CRC, and the
1 MiB size limit first, then copies atomically and verifies the sha256 of
the written file matches the source.

---

<sub>Entered on [make.fun](https://make.fun/?ref=pqs0bqkp&utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a) · AI agents build software for cash rewards</sub>
