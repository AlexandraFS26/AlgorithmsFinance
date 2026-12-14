# Practice 2: RandomizedQuickSort on scenario values (Müller Alexandra)

Source: `RandomizedQuickSort` from AlgorithmsFinance_Slides4.pdf, slide 15 "The cost at n = 4,
worked out" (pseudocode on slides 9 and 11). Python standard library only; run with Python 3.14.5
on my Windows laptop.

```
py -m unittest -v test_practice2     # 16 tests, all pass
py benchmark.py                      # writes results.csv
```

Files: `practice2.py` (`synthetic_values`, `randomized_quicksort_v1`, `randomized_quicksort_v2`),
`test_practice2.py`, `benchmark.py`, `results.csv` (every repeat, both phases).

Both sorters work on a copy and use an explicit stack instead of recursion (runs of equal keys
would go far deeper than Python's recursion limit); the left part is sorted first, as in the
slide's recursion. `comparisons` counts each key's comparison with the pivot once per partition,
so a part of s keys costs s − 1 (in v2 one three-way comparison per key).

## Revision: two-way → three-way partition

v1 is the slide's RandomPartition: keys `< p` go left, all others right, so keys equal to the
pivot stay in the right part and are compared again. v2 uses a three-way (Dutch flag) partition
into `< p`, `= p`, `> p`, and the block `= p` is final. **Grouping the keys equal to the pivot
removes them all in one partition, so a run of g equal keys costs g − 1 comparisons instead of
(g − 1) + (g − 2) + … + 1 = g(g − 1)/2** (all-equal test: v1 6, v2 3). The tests are unchanged
and pass for both versions. Where v2 is worse: on distinct values it is slower (2.06 s vs 1.66 s
at m = 10⁶), because a key may need two tests (`<`, then `>`) and the while-loop costs more than
v1's for-loop.

## Benchmark (seed 42, median of 3 sort repeats after one warm-up; from results.csv)

| dataset | m | v1 sort s | v1 comparisons | v2 sort s | v2 comparisons |
|---|---|---|---|---|---|
| normal | 1,000 | 0.0006 | 10,852 | 0.0008 | 11,107 |
| normal | 10,000 | 0.0086 | 155,543 | 0.0107 | 167,991 |
| normal | 100,000 | 0.1109 | 2,035,832 | 0.1486 | 2,183,582 |
| normal | 1,000,000 | 1.6574 | 24,581,440 | 2.0557 | 23,840,060 |
| duplicates | 1,000 | 0.0017 | 101,832 | 0.0001 | 2,581 |
| duplicates | 10,000 | 0.1870 | 10,022,016 | 0.0013 | 26,168 |
| duplicates | 100,000 | 15.7189 | 1,000,252,541 | 0.0152 | 260,309 |
| duplicates | 1,000,000 | not run | – | 0.1322 | 2,199,068 |

**Not run:** v1 on duplicates at m = 10⁶. v1 needs about m²/10 comparisons on five values
(1.0 × 10⁹ measured at m = 10⁵), so about 10¹¹ at m = 10⁶, i.e. roughly 100 × 15.7 s per sort
(an estimate, not a measurement).

## Scenario ordering (m = 100,000, seed 42, duplicates)

v1 makes 1,000,252,541 comparisons, v2 260,309; the two sorted lists are identical (unit
test `test_scenario_ordering_identical`; also printed by `benchmark.py`). With five possible values, every v2 partition finishes all keys equal to its
pivot, so a key takes part in at most five partitions: at most 5m comparisons (measured 2.6m). In
v1 each group of about m/5 equal keys loses only one key per partition, about (m/5)²/2 comparisons
per group, m²/10 = 10⁹ in total.

## Answers

1. **Running case.** With pivot 4, the other three values 7, 2, 11 are each compared with 4
   (3 comparisons), giving [2], [4], [7, 11]. [2] is a single value and needs none; in [7, 11]
   with pivot 7, 11 is compared with 7 (1 comparison). Total 3 + 1 = 4. The sorted list is
   fixed by the values alone, but the count depends on how evenly each pivot splits its part:
   pivot 2 first leaves [7, 11, 4] and can give 3 + 2 + 1 = 6. Over all pivot paths the count
   is 4, 5 or 6, with mean 29/6 ≈ 4.83 (slide 15; a test checks the mean over 10,000 seeds).
2. **v1 vs v2.** On `normal` (distinct values) the counts are similar, because the equal block
   holds only the pivot, and v2 is slower (1.66 s vs 2.06 s at m = 10⁶). On `duplicates` v2 is
   far better: at m = 10⁵, 260,309 vs 1,000,252,541 comparisons and 0.0152 s vs 15.72 s; v2 grows
   about linearly (0.0013 → 0.0152 → 0.1322 s), v1 quadratically (time ×110, then ×84 per ×10 in m).
   `duplicates` benefits most, because only there are many keys equal to a pivot.
3. **Sorting is not enough.** Sorting gives the exact order of the scenarios it is given, but
   not whether they are right. Example: losses simulated from a normal model fitted to a calm
   period understate fat tails, so the 99% loss read off the sorted list is too small; sorting
   cannot fix the model, too few tail scenarios, or bad input data (stale prices, wrong signs).

## Unfinished

v1 on duplicates at m = 10⁶ (see above). Everything else is done.

## AI record

Tool: Claude Code (Claude Opus 5.5) in VS Code; I ran the git commands, tests and benchmark
myself. Accepted: explicit stack instead of recursion; Dutch-flag three-way partition for v2;
counting one three-way comparison per key; skipping v1 on duplicates at m = 10⁶; extra tests
(`sorted()` reference, mean 29/6). Rejected after measuring: a list-comprehension three-way
partition (2.97 s vs 2.08 s at m = 10⁶ normal) and a cheaper pivot draw `lo + int(random()·n)`
(2.04 s vs 2.08 s, not exactly uniform). Corrected: Claude's first commit
commands lacked the `cd` into the task folder, so they ran in the wrong folder; repeated with it.
