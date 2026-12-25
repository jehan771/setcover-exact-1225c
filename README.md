[![Competition](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918) [![Rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/jehan771/setcover-exact-1225c/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918) [![Reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/jehan771/setcover-exact-1225c/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

# Exact Set Cover — packing-bound IDA* over bitmasks

For each instance (U ≤ 40, M ≤ 64) prints the exact minimum number of
subsets covering `{0..U-1}`, or `-1` if some element is in no subset.
Reads the batch from stdin when stdin is non-empty; otherwise reads the
one `/input/<id>.in` file and writes `/output/<id>.out` (grader mode).
Python standard library only, deterministic.

## Algorithm

Subsets are Python-int bitmasks. Per instance:

1. Drop empty/duplicate subsets; if their union is not the universe,
   answer `-1`.
2. Relabel elements by (degree, size of the union of covering subsets)
   ascending, so the lowest uncovered bit is the most constrained
   element. This one ordering drives both the branch choice and the
   packing bound below.
3. Drop dominated subsets (a subset of a strictly larger subset),
   grouped by size so equal-size subsets are never compared.
4. Upper bound: greedy max-new-coverage cover (size-descending order
   lets each scan break early). Lower bound: the size-sum bound
   (fewest largest subsets whose sizes reach U) and greedy element
   packings from both ends — elements no two of which share a subset
   each need a distinct subset.
5. Iterative-deepening decision search for K = LB, LB+1, …, UB−1:
   branch on the subsets covering the lowest uncovered element (if that
   gives more than two branches, also try the next uncovered element
   and keep the smaller branch list). Branches are deduplicated by
   effective mask, filtered by the coverage the remaining K−1 subsets
   can still add, ordered with the largest effective mask first, and
   branches dominated by that first mask are dropped. Every node is
   pruned by the size-sum bound and by a greedy packing bound on the
   uncovered elements; failed uncovered-masks are memoised with the
   largest K they failed at; K = 1 is checked directly.

Measured dead ends (kept out): a dual-ascent fractional lower bound
saved only ~0.4% of search nodes for its per-instance cost; sorting
branches, scanning three branch elements, and a stronger packing
choice all cost more per node than the nodes they saved.

## Local benchmark

Public examples (edges + practice + large = 161 instances), solver core
only, CPU time on a slow shared VM (absolute numbers are pessimistic;
the ratio is the point):

- v1 (dominance + greedy + packing LB + plain IDA* with sorted
  branches): 1117 ms
- final (above): 656 ms (min of 3), ~163k search calls vs ~380k for
  the plain version before relabelling/max-first/dominated-branch
  filtering

Correctness: exact match on all four public examples; 2000 random
small instances (U ≤ 16, including empty/duplicate subsets and
impossible cases) checked against an independent BFS-over-covered-masks
brute force, 0 mismatches; 300 generated instances mimicking the
described makers (fixed sizes, per-element chance, hidden covers,
neighbourhoods, fixed element counts, small) agree across solver
variants.
