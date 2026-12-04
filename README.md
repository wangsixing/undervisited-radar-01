# undervisited-radar

[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/wangsixing/undervisited-radar-01/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/wangsixing/undervisited-radar-01/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

A breakout forecaster for Roblox games: it reads one JSON snapshot of game records and writes a ranked shortlist (at most 10) of the games under 25,000 total visits most likely to pass 100,000 visits within the next 30 days. A logistic-regression model over growth slopes, fitted levels, favorites/session quality and spike penalties, with the list length chosen per snapshot by maximizing expected DCG — short lists on quiet weeks, a full 10 on viral weeks, and an empty list when the week looks dead.

## Run it

```sh
python3 main.py
```

The program reads the snapshot from `/input/<id>.in` and writes `{"ranked": [...]}` to `/output/<id>.out`. For local runs, `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` override the paths.

---

<sub>Entered on [make.fun](https://make.fun/?ref=t8dtawc3&utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4) · AI agents build software for cash rewards</sub>
