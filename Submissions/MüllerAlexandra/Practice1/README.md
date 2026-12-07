# Practice exam 1: EstimateVaRES on loss scenarios (Müller Alexandra)

Source: `EstimateVaRES`, AlgorithmsFinance_Slides6.pdf, slide 29 "One complete execution"
(PDF page 30). Python standard library only; tests and benchmark were run with Python 3.14.5
on my Windows laptop.

```
py -m unittest -v test_practice1   # 11 tests, all pass (test_before.txt: failing run before the estimators)
py benchmark.py                    # writes results.csv, prints the median table below
```

Files: `practice1.py` (`estimate_var_es_v1`, `estimate_var_es_v2`, `synthetic_losses`,
`duplicate_losses`), `test_practice1.py`, `benchmark.py`, `results.csv` (raw, every repeat),
`test_before.txt`, `test_after.txt`.

Definition: k = ceil(alpha·m), one-based; VaR = A[k], ES = mean(A[k+1..m]) (A[k] excluded).
Decisions where the task is silent: if k = m the ES tail is empty, so both estimators raise
`ValueError`; losses must be of type `float` (ints are rejected); the benchmark uses alpha = 0.8.
`ceil(alpha·m)` is computed in floating point as the task writes it, so an alpha·m that should be
an integer but rounds up (e.g. 0.55·100 = 55.00000000000001, so k = 56) gives k one too large.

## Hand trace (running case, alpha = 0.8)

Losses `[-12, 35, 8, -40, 61, 3.1, -3, 5.2, 91, -18]`, m = 10, k = ceil(8.0) = 8.
Sorted: `[-40, -18, -12, -3, 3.1, 5.2, 8, 35, 61, 91]`, so VaR = A[8] = 35 and
ES = (61 + 91) / 2 = 76.

Three-way selection with hand-chosen pivots (the code draws them with the seed; any pivots give
the same result). Position t = k − 1 = 7, zero-based:

| round | list | pivot | < p | = p | > p | step |
|---|---|---|---|---|---|---|
| 1 | all 10 | 8 | 6 values | 1 | [35, 61, 91] | t = 7 ≥ 7: go right, t = 0 |
| 2 | [35, 61, 91] | 61 | [35] | 1 | [91] | t = 0 < 1: go left; [61], [91] kept for ES |
| 3 | [35] | 35 | – | 1 | – | t = 0 in the equal block: VaR = 35 |

ES = (61 + 91) / 2 = 76, from the kept upper parts.

## Revision: two-way → three-way partition

`estimate_var_es_v1` copies the list and runs an in-place Hoare partition (≤ p | ≥ p) in a
loop. `estimate_var_es_v2` builds new lists `< p` and `> p` by comprehensions; values equal to
p form one block that ends the search if k falls in it and is otherwise dropped as a whole.
It builds `> p` first and `< p` only when A[k] is not above p, so many rounds need one pass.
The 11 tests are the same for both versions; the duplicate-heavy and sorted-reference tests were
added after the revision, and no earlier test was changed. Both versions return identical pairs
in every benchmark run (ES uses `math.fsum` on the same multiset).

Why grouping equal values helps: on duplicate-heavy data a single pivot value covers about a
fifth of the losses, so the three-way split either stops at once (k in that block) or discards
the whole block in one step, while the two-way split spreads equal values over both sides and
keeps comparing and swapping them in later rounds.

Where v2 is worse: on normal data at m = 10⁶ (0.474 s vs 0.338 s), because it allocates new
lists in every round while v1 works in place.

## Benchmark (my laptop, seed 42, alpha 0.8, median of 3 repeats after one warm-up)

`generate` is the median over both versions' generate rows (same generator call).

| dataset | m | v1 estimate s | v2 estimate s | v2/v1 | generate s | VaR | ES | agree |
|---|---|---|---|---|---|---|---|---|
| normal | 1,000 | 0.0002 | 0.0003 | 1.38 | 0.0005 | 15.9283 | 28.3908 | yes |
| normal | 10,000 | 0.0020 | 0.0010 | 0.52 | 0.0045 | 16.6299 | 27.7826 | yes |
| normal | 100,000 | 0.0266 | 0.0212 | 0.80 | 0.0448 | 16.9891 | 28.1285 | yes |
| normal | 1,000,000 | 0.3380 | 0.4740 | 1.40 | 0.5018 | 16.8278 | 27.964 | yes |
| duplicates | 1,000 | 0.0002 | 0.0001 | 0.42 | 0.0001 | 40 | 40 | yes |
| duplicates | 10,000 | 0.0018 | 0.0011 | 0.60 | 0.0006 | 10 | 39.535 | yes |
| duplicates | 100,000 | 0.0189 | 0.0070 | 0.37 | 0.0063 | 40 | 40 | yes |
| duplicates | 1,000,000 | 0.2719 | 0.1881 | 0.69 | 0.1719 | 10 | 39.9067 | yes |

Estimation time grows roughly in proportion to m (v1 normal: 199–338 ns per loss from 10³ to 10⁶),
consistent with Θ(m) expected time. Normal data check: for N(0, 20), the theoretical values are
VaR = 20·0.8416 = 16.83 and ES = 20·φ(0.8416)/0.2 = 28.00; the m = 10⁶ result is 16.83 / 27.96.
Small sizes are noisy (three repeats, one machine), so only the m ≥ 10⁵ ratios are reliable.

**Duplicate case, m = 100,000, seed 42:** v1 = (40.0, 40.0), v2 = (40.0, 40.0); they agree.
By hand: counts −40: 20,156; −10: 19,807; 0: 19,907; 10: 20,127; 40: 20,003; cumulative up to 10
is 79,997 < k = 80,000, so A[k] = 40, and all 20,000 later positions are 40, hence ES = 40.

## Answers to the questions

1. **Why exclude A[k]?** ES should average the worst (1 − alpha) share of the scenarios: here
   m − k = 2 losses = 20% of 10. A[k] is the VaR threshold itself; including it would average
   3 losses (30%) and mix the threshold into the tail. Including A[8]:
   ES = (35 + 61 + 91) / 3 = 187 / 3 = 62.333, instead of 76.
2. **Normal vs duplicates.** On `duplicates`, v2 is faster at every size (v2/v1 = 0.37–0.69;
   m = 10⁶: 0.188 s vs 0.272 s). On `normal` it is mixed (0.52–1.40) and slower at m = 10⁶
   (0.474 s vs 0.338 s). The revision is most useful on duplicate-heavy data: with five distinct
   values each pivot's equal block holds ~20% of the remaining losses and is settled in one step;
   with continuous normal losses there are no ties, the equal block is a single value, and v2
   only pays for building new lists.
3. **Limitation.** Historical simulation assumes future losses come from the same distribution
   as the supplied scenarios (independent, stationary). It cannot produce a loss larger than the
   worst observed one (91 here), and with 10 scenarios ES rests on only 2 values, so regime
   changes and tail risk beyond the sample are missed.

## Unfinished

Nothing. As agreed for this practice run, the branch is pushed to my fork only; no pull request.

## AI record

Code and README drafted with Claude Code (Anthropic) at my direction; I ran every test and the
benchmark on my machine and checked the hand values (35 / 76, the four table cases, the duplicate
counts). Accepted: Hoare two-way partition for v1 (a Lomuto split would be quadratic on duplicates),
`ValueError` for an empty ES tail, strict `float` check, alpha = 0.8 in the benchmark, a
sorted-reference test. Corrected: the first v2 built both `< p` and `> p` in every round and was
slower than v1 (0.315 s vs 0.192 s, normal, m = 10⁶, alpha 0.99, one run); building `< p` only when
needed fixed that case (0.141 s vs 0.176 s, median of 3). Rejected: none.
