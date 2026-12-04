Stage 1 | Accepted | Use the task's required `Class6` submission folder name | Aligns the repository path with page 9.
Stage 1 | Accepted | Treat the lab as synthetic-data-only and set `data_path` to null | The task supplies generators, not a dataset.
Stage 1 | Accepted | Convert the PDF requirements into atomic, page-cited checks | Supports test-first implementation in later stages.
Stage 2 | Accepted | Skip EDA infrastructure because the task supplies no external dataset | Avoids unnecessary files and invented observations.
Stage 2 | Accepted | Centralize seeds, sizes, tolerances, and market parameters in config | Makes later tests and measurements reproducible.
Stage 2 | Accepted | Define expected results independently before implementation | Prevents tests from copying algorithm behavior.
Stage 3 | Accepted | Parameterize the task examples over both required pricer versions | Reruns unchanged correctness rules on each implementation.
Stage 3 | Accepted | Test generator reproducibility, zero rejection, distribution, and coverage separately from pricing | Preserves the task's generator-estimator separation.
Stage 3 | Accepted | Use `ValueError` for task-mandated invalid inputs | Provides one consistent exception contract where the PDF does not name a type.
Stage 4 | Corrected | Implement synthetic draw generators before the estimator and keep their tests separate | Matches the task's required tests-and-synthetic-data-first sequence.
Stage 4 | Accepted | Implement the baseline with one pass and running payoff sums | Matches the algorithm required on PDF page 4.
Stage 4 | Accepted | Preserve the verified baseline and add Welford as a separate function | Improves numerical stability while retaining the required original version.
Stage 4 | Accepted | Alternate pricer order and keep generation outside estimation timing | Makes the required local comparison fair and reproducible.
Stage 4 | Accepted | Measure streamed and stored draws in separate tracemalloc runs | Includes list allocation while preventing cross-run peak contamination.
Stage 5 | Accepted | Report ratio-based convergence instead of adding a plot | The task permits ratios and the minimal-code rule discourages unnecessary figures.
Stage 5 | Accepted | Add a direct seeded-price reproducibility test | Closes the explicit same-seed, same-result requirement.
Stage 5 | Accepted | Omit a dashboard | The task requests minimal code and does not name a dashboard deliverable.

