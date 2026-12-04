"""Run from this directory: python3 -B benchmark.py. Stdlib only."""
import csv
import gc
from math import sqrt
from time import perf_counter
import tracemalloc

from draws import grid_draws, normal_draws
from pricing import black_scholes_call, price_call_mc, price_call_mc_sums

PARAMS = (100, 100, .04, .20, 1)


def main():
    exact = black_scholes_call(*PARAMS)
    rows = []
    # Warm up both kernels and both generators outside all measurements.
    for pricer in (price_call_mc_sums, price_call_mc):
        pricer(*PARAMS, list(normal_draws(10000, 42)))
        pricer(*PARAMS, list(grid_draws(10000)))
    jobs = [('sums', price_call_mc_sums, m) for m in (1000, 10000, 100000, 1000000)]
    jobs += [('Welford', price_call_mc, m) for m in (10, 100, 1000, 10000, 100000, 1000000)]
    jobs += [('grid', price_call_mc, m) for m in (10, 100, 1000, 10000, 100000)]
    for version, pricer, m in jobs:
        seed = '' if version == 'grid' else 42
        for repeat in range(1, 4):
            gc.collect()
            start = perf_counter()
            values = list(grid_draws(m) if version == 'grid' else normal_draws(m, seed))
            generated = perf_counter()
            estimate, se = pricer(*PARAMS, values)
            finished = perf_counter()
            # Release the list before the next timer; no destruction of old
            # lists is charged to a subsequent generation measurement.
            del values
            for phase, seconds in (('generation', generated - start),
                                   ('estimation', finished - generated),
                                   ('total', finished - start)):
                rows.append(dict(version=version, m=m, seed=seed, repeat=repeat,
                                 phase=phase, seconds=seconds, estimate=estimate,
                                 standard_error=se, abs_error=abs(estimate - 9.9251),
                                 exact_abs_error=abs(estimate - exact), sqrt_m_se=sqrt(m) * se,
                                 peak_bytes=''))
    # Optional memory experiment: trace list construction, not just pricing.
    # This is deliberately separate from every runtime measurement above.
    for phase in ('memory_stream', 'memory_list'):
        gc.collect()
        tracemalloc.start()
        values = normal_draws(1000000, 42)
        if phase == 'memory_list':
            values = list(values)
        estimate, se = price_call_mc(*PARAMS, values)
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        del values
        rows.append(dict(version='Welford', m=1000000, seed=42, repeat=1,
                         phase=phase, seconds='', estimate=estimate, standard_error=se,
                         abs_error=abs(estimate - 9.9251), exact_abs_error=abs(estimate - exact),
                         sqrt_m_se=1000 * se, peak_bytes=peak))
    with open('results.csv', 'w', newline='', encoding='ascii') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f'Wrote {len(rows)} raw observations to results.csv')


if __name__ == '__main__':
    main()
