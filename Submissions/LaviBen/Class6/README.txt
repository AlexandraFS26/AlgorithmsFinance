Class 6: Monte Carlo pricing of a European call

Run from this directory with the Python standard library:
  python3 -B -m unittest -v
  python3 -B benchmark.py

The original 10 tests failed against the stubs before implementation and
passed with running sums. The same pricing tests also pass with Welford.
The final suite has 13 test methods and runs the shared pricing cases on both
versions. Both give 188/200 intervals containing 9.9251 with 1,000 paths and
seeds 1 through 200.
On the 100,000 seed-42 draws the mean is 0.000655, the sample variance
is 1.002636, and the share below 1.96 is 0.97495. The test bounds are
six sampling SDs for the normal mean and variance and the binomial share.

Five-draw trace
---------------
Use ST = 100 exp(0.02 + 0.20 Z) and Y = exp(-0.04) max(ST - 100, 0).
Update s by Y and s2 by Y squared. Displayed values are rounded.

    Z          ST          Y           s          s2
  0.5  112.749685  12.249763   12.249763   150.056690
 -1.0   83.527021   0.000000   12.249763   150.056690
  1.5  137.712776  36.234037   48.483800  1462.962150
  0.0  102.020134   1.940923   50.424724  1466.729334
 -0.5   92.311635   0.000000   50.424724  1466.729334

C = s/5 = 10.0849. The sample variance (s2 - s*s/5)/4 is 239.5497.
Dividing the sample variance by 5 and taking the square root gives
standard error 6.9217.

Welford accumulates centered squared deviations directly. With three
nearly equal payoffs its standard error is about 1.38e-8, while running
sums lose the difference to cancellation. The 21-identical-payoff test
exposed a spurious standard error of 8.23e-9 in running sums before the
fix. Running sums now return zero standard error when all payoffs match
exactly. Both pricers read the draws once and use constant extra space.

Grid comparison
---------------
The required error is the absolute distance to 9.9251. For the grid it
falls by factors of 11.44, 10.22, and 9.10 over the first three tenfold
increases, close to a rate of 1/m. The last factor is 4.92 because 9.9251
rounds the exact price (9.9250537173). Against the exact price the last
factor is 10.02. The seed-42 random errors fluctuate across sample sizes.
The grid has lower absolute error at four of the five tested sizes.
The random standard error is about 0.490, 0.144, and 0.0457 for 1k, 10k,
and 100k draws, consistent with the expected 1/sqrt(m) scaling.

The grid has no seed. Its reported standard error is payoff dispersion
divided by sqrt(m) and has no sampling interpretation for quadrature.
At 1,000 points the nominal interval is [9.02886, 10.81401]. It contains
the benchmark on all 200 identical repeats, so the resulting coverage
count gives no estimate of a sampling probability. Ten values in each of
12 dimensions would require 10^12 Cartesian grid points. Quasi-Monte
Carlo uses low-discrepancy points in the joint space at a chosen budget.

Timing medians in seconds
-------------------------
Measured 4 December 2026 on CPython 3.14.7, macOS 15.5 arm64.

       m  version   generation  estimation    total
   1,000  sums        0.000118    0.000120  0.000237
   1,000  welford     0.000118    0.000143  0.000262
  10,000  sums        0.001139    0.001230  0.002383
  10,000  welford     0.001139    0.001494  0.002640
 100,000  sums        0.012268    0.012970  0.025775
 100,000  welford     0.012268    0.017279  0.029547
1,000,000 sums        0.128739    0.140652  0.272663
1,000,000 welford     0.128739    0.164352  0.294397

Each repeat uses one timed list of seed-42 draws for both estimators.
Total is generation plus estimation within a repeat. The table takes
medians from the three raw repeats for each phase. All repeats and the
separate accuracy comparison are in results.csv. At 1,000,000 draws,
both prices round to 9.914383 and both standard errors to 0.014402.
The absolute error is 0.010717 and the standard error times sqrt(m) is
14.4017. Median total time per path ranges from 0.237 to 0.273 microseconds
for sums and 0.262 to 0.295 microseconds for Welford, consistent with
linear scaling on this run.

Peak traced memory
------------------
At 1,000,000 seed-42 draws, Welford peaked at 3,344 traced bytes with a
generator and 32,450,360 traced bytes with a list. Both gave identical
estimates and standard errors. Tracing began before input creation and
ended after pricing, while the list was still referenced. These are
Python allocation peaks from a separate run. See the two memory rows
in results.csv.

AI record
---------
Codex assisted with the tests, pricers, and benchmark. Adopted suggestions
included forcing consecutive zero redraws, checking a negative rate at
four years, testing nearly equal payoffs against sample standard deviation,
and checking exact payoff equality in running sums. The rendered handout
confirmed the high-strike test is 10^9. The first payoff-branch trial was
rejected because running sums missed the 1.05x speedup target. After the
correctness fix, the branch gave identical results and a median estimation
speedup of 1.094x for sums and 1.108x for Welford in nine paired trials on
the same 300,000 seed-42 draws. The final pricers use the branch.
