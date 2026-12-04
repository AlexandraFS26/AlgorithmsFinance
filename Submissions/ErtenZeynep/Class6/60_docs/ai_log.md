Stage 1 | Accepted | Use the task's required `Class6` submission folder name | Aligns the repository path with page 9.
Stage 1 | Accepted | Treat the lab as synthetic-data-only and set `data_path` to null | The task supplies generators, not a dataset.
Stage 1 | Accepted | Convert the PDF requirements into atomic, page-cited checks | Supports test-first implementation in later stages.
Stage 2 | Accepted | Skip EDA infrastructure because the task supplies no external dataset | Avoids unnecessary files and invented observations.
Stage 2 | Accepted | Centralize seeds, sizes, tolerances, and market parameters in config | Makes later tests and measurements reproducible.
Stage 2 | Accepted | Define expected results independently before implementation | Prevents tests from copying algorithm behavior.
Stage 3 | Accepted | Parameterize the task examples over both required pricer versions | Reruns unchanged correctness rules on each implementation.
Stage 3 | Accepted | Test generator reproducibility, zero rejection, distribution, and coverage separately from pricing | Preserves the task's generator-estimator separation.
Stage 3 | Accepted | Use `ValueError` for task-mandated invalid inputs | Provides one consistent exception contract where the PDF does not name a type.

