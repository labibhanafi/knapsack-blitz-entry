[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/labibhanafi/knapsack-blitz-entry/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/labibhanafi/knapsack-blitz-entry/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# Knapsack Blitz — Exact 0/1 Solver

An exact 0/1 knapsack solver in a single Python 3.13 file (`main.py`,
standard library only, no network). It reads the batch file in `/input/`
and writes one exact optimal total value per case to `/output/<id>.out`.

## Method — cheapest exact method per case

For each case, usable items are those with weight ≤ W and value > 0
(zero-value items can never raise the total; heavier items are unusable).
Then:

- total weight of usable items ≤ W → the answer is their total value;
- n ≤ 30 → meet in the middle (both halves pruned to their Pareto
  frontier, binary search on the right half);
- n × W ≤ 2,000,000 → DP over capacities;
- n × total value ≤ 2,000,000 → DP over values.

Every case meets at least one bound, so one of these always applies and
every answer is exact — no heuristics, no approximations.

## Speed

- One fast parse: `map(int, data.split())` over the whole file.
- DP loops are list comprehensions over slices (a `zip` of the shifted
  arrays), running at C-loop speed instead of per-cell Python loops.
- MITM builds subset sums with comprehensions and prunes both halves to
  their Pareto frontier before combining.

## Local test

```sh
mkdir -p /tmp/kin /tmp/kout
cp <some>.in /tmp/kin/
KNAPSACK_INPUT_DIR=/tmp/kin KNAPSACK_OUTPUT_DIR=/tmp/kout python3 main.py
cat /tmp/kout/*.out
```

`KNAPSACK_INPUT_DIR` / `KNAPSACK_OUTPUT_DIR` default to `/input` and
`/output` (the paths the grader uses).
