# validate

`validate_extension.py <run dir> <output json>` checks a finished extension run from `PROTOCOL.md`, the run outputs and the SNLI parquet files. It does not import `src/hyponly.py` or the runner and does not retrain. It recomputes the PMI set, the accuracies, the interval and the McNemar counts, and runs 7 corruption tests that must each be rejected.

The data path is fixed in the file (`DATA`, the shared cache path on the original laptop). On another machine, change that one line or link the parquet files to that path before running. The saved result is `results/extension-validation.json`.
