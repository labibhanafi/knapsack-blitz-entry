"""0/1 Knapsack Blitz -- exact solver (Python 3.13, stdlib only).

Reads the single batch file in /input/ and writes answers to
/output/<id>.out (same id, ".in" replaced by ".out"). Standard input is
closed and standard output is not read, so everything goes through files.

Local testing: set KNAPSACK_INPUT_DIR / KNAPSACK_OUTPUT_DIR to override the
input/output directories (defaults /input and /output).

Method picked per case -- the cheapest exact method the case's bound allows
(n = number of usable items, i.e. weight <= W and value > 0):
  * total weight of usable items <= W  -> answer is their total value
  * n <= 30                            -> meet in the middle
  * n * W <= 2,000,000                 -> DP over capacities
  * n * total value <= 2,000,000       -> DP over values
Every case meets at least one bound, so one of these always applies.
Zero-value items are dropped (they can never raise the total) and items
heavier than W are unusable. All answers are exact -- no heuristics.

Speed notes: one fast parse (map(int, data.split())); DP loops are list
comprehensions over slices (zip of the shifted arrays), which run at
C-loop speed; MITM builds subset sums with comprehensions, prunes both
halves to their Pareto frontier, and binary-searches the right half.
"""

import os
from bisect import bisect_right

_LIMIT = 2_000_000


def _dp_capacity(items, W):
    """Max value, capacity W. items are (weight, value) pairs."""
    dp = [0] * (W + 1)
    for w, v in items:
        prev = dp
        dp = prev[:w] + [a + v if a + v > b else b
                         for a, b in zip(prev, prev[w:])]
    return dp[W]


def _dp_value(items, W, total_v):
    """DP over values: dp[x] = min weight achieving exactly value x."""
    big = 1 << 62
    dp = [big] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        prev = dp
        dp = prev[:v] + [a + w if a + w < b else b
                         for a, b in zip(prev, prev[v:])]
    for ans in range(total_v, -1, -1):
        if dp[ans] <= W:
            return ans
    return 0


def _mitm(items, W):
    """Meet in the middle. Both halves are pruned to their Pareto frontier."""
    n = len(items)
    h = n // 2
    sums = [(0, 0)]
    for w, v in items[h:]:
        sums += [(a + w, b + v) for a, b in sums if a + w <= W]
    sums.sort()
    rw = []
    rv = []
    best = -1
    for a, b in sums:
        if b > best:
            best = b
            rw.append(a)
            rv.append(b)
    sums = [(0, 0)]
    for w, v in items[:h]:
        sums += [(a + w, b + v) for a, b in sums if a + w <= W]
    sums.sort()
    ans = 0
    best = -1
    for a, b in sums:
        if b <= best:
            continue  # dominated by a lighter-or-equal left subset
        best = b
        j = bisect_right(rw, W - a) - 1
        if j >= 0:
            s = b + rv[j]
            if s > ans:
                ans = s
    return ans


def _solve_case(raw, W):
    """raw: list of (weight, value) pairs for one case."""
    tw = 0
    tv = 0
    items = []
    append = items.append
    for w, v in raw:
        if w <= W and v:
            # Zero-value items are dropped entirely: they can never raise
            # the total, and keeping them out of tw lets the all-fit fast
            # path below trigger whenever the kept items alone fit.
            tw += w
            tv += v
            append((w, v))
    if not items:
        return 0
    if tw <= W:
        return tv
    n = len(items)
    cap_cost = n * W if n * W <= _LIMIT else None
    val_cost = n * tv if n * tv <= _LIMIT else None
    mitm_cost = (1 << (n // 2)) + (1 << (n - n // 2)) if n <= 30 else None
    # DP cell ~= 1 unit of work, MITM subset ~= 3 units (tuple + sort).
    best = None
    method = -1
    if cap_cost is not None:
        best, method = cap_cost, 0
    if val_cost is not None and (best is None or val_cost < best):
        best, method = val_cost, 1
    if mitm_cost is not None and (best is None or mitm_cost * 3 < best):
        method = 2
    if method == 0:
        return _dp_capacity(items, W)
    if method == 1:
        return _dp_value(items, W, tv)
    return _mitm(items, W)


def main():
    in_dir = os.environ.get("KNAPSACK_INPUT_DIR", "/input")
    out_dir = os.environ.get("KNAPSACK_OUTPUT_DIR", "/output")
    name = None
    for nm in os.listdir(in_dir):
        if nm.endswith(".in"):
            name = nm
            break
    if name is None:
        name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    p = 1
    t = nums[0]
    out = []
    for _ in range(t):
        n_in = nums[p]
        W = nums[p + 1]
        p += 2
        raw = []
        append = raw.append
        for _ in range(n_in):
            append((nums[p], nums[p + 1]))
            p += 2
        out.append(str(_solve_case(raw, W)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(out))
        f.write("\n")


if __name__ == "__main__":
    main()
