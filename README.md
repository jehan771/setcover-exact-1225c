[![Competition](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918) [![Rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/jehan771/setcover-exact-1225c/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918) [![Reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/jehan771/setcover-exact-1225c/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

# Exact Set Cover Benchmark (Python)

Exact minimum set cover for batches of instances (`U <= 40`, `M <= 64`),
one integer per case: the minimum number of subsets covering the universe,
or `-1` if impossible. Reads `/input/<id>.in` and writes `/output/<id>.out`
in grader mode; also supports stdin/stdout when stdin is non-empty.
Python 3.13, standard library only, subsets as integer bitmasks.

## Algorithm

1. Drop empty/duplicate subsets; if their union is not the universe, `-1`;
   if some subset is the whole universe, answer `1`.
2. Relabel elements by (degree, union size of covering subsets) ascending,
   so the lowest bit is the most constrained element.
3. Drop dominated subsets (a subset of another subset is never needed).
4. Upper bound: greedy max-new-coverage.
5. Lower bound: max of the size-sum bound (largest subset sizes) and a
   packing bound (greedily pick pairwise-incompatible elements — no subset
   covers two of them — from both ends; each needs its own subset).
6. IDA*: for `K = LB .. UB-1`, depth-first search branching on the subsets
   covering the lowest uncovered element (checking the second uncovered
   element when that branches more than twice and branching on the
   narrower one). Effective masks are deduplicated, branches dominated by
   another branch are dropped, branches too small to leave a coverable
   remainder are filtered, largest branch first. Every node is pruned by
   the size-sum and two-ended packing bounds, and failed uncovered masks
   are memoized with the largest remaining budget that failed (reused
   across `K` iterations).

## Local benchmark

Public kit examples (163 cases total; `ex1-brief` 2, `ex2-edges` 40,
`p1-practice` 61, `p2-large` 60), all outputs matching the reference:

- v1 (reductions + greedy + size-sum LB + plain IDA*): `ex2-edges`
  2470 ms, `p1-practice` and `p2-large` each timed out at >6000 ms
  (single subprocess runs).
- Final: ~552 ms minimum in-process for `ex2-edges` + `p1-practice` +
  `p2-large` (161 cases, best of repeated alternating runs on a noisy
  shared machine; medians were higher).

Correctness was also checked against a brute-force DP over masks on
800 random small instances (`U <= 14`, including empty/duplicate subsets
and impossible cases): 0 mismatches.
