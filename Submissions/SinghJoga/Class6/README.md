# Class 6 Lab — European call pricing

Python 3.10+ and the standard library. The running-sums and Welford estimators both process an iterable in one pass. Welford avoids the cancellation that can erase the variance of nearly identical payoffs.

## Run from this lab directory

~~~sh
cd 04_code
python -B -m unittest discover -s ../03_tests -v
python -B -c "import price_call_mc as p; p.price_call_mc = p.price_call_mc_welford; import unittest; unittest.main(module=None, argv=['unittest','discover','-s','../03_tests','-v'])"
python -B benchmark.py
~~~

The two test commands run the same nine cases against running sums and Welford. The benchmark rewrites [results.csv](04_code/results/results.csv) with the grid comparison and the three runtime repeats plus medians.

## Grid answers

- Against the lab reference of 9.9251, the midpoint grid had lower absolute error at four of the five sizes. The endpoint error fell roughly as m^-0.93 for the grid and m^-0.53 for the seed-42 random sequence.
- The grid has no seed. Its reported standard error does not give a 95% confidence interval. At 1,000 draws the nominal interval contains the reference, so repeating it 200 times gives the same hit 200 times.
- A 12-dimensional grid with 10 values per dimension needs 10^12 points. Quasi-Monte Carlo places low-discrepancy points directly in the multidimensional domain and avoids building the full Cartesian product.

## AI use

I used Codex to read the lab, derive the five-draw check, draft the tests and minimal standard-library implementation, and run and verify the benchmark. I approved each stage and accepted the test-first design and shared-input timing. I corrected the source to the Lab PDF and chose to keep my five-folder workflow for local work. The measurements in the CSV come from actual runs.
