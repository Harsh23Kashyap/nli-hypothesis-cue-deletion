# scripts

- `baseline_dev.py <output dir>`: trains the hypothesis-only model on the SNLI training split and scores the validation split against the majority class.
- `run_extension.py <output dir>`: the sealed extension run (PMI deletion against three frequency-matched control deletions on the 8,000-row test cohort). It checks the seal first and refuses an output directory that already exists.

Run both with `environment/.venv/bin/python` from the package folder, with `SNLI_DIR` pointing at the parquet files. Each takes a few minutes on a laptop CPU.
