# Exposure ledger

Every read of evaluation data, newest last.

| Date | Split | What was looked at | By |
|---|---|---|---|
| 2026-12-05 | train, validation, test | row counts and label counts only (no text, no predictions) | environment preflight |
| 2026-12-05 | train | full hypotheses, used to fit the development baseline | scripts/baseline_dev.py |
| 2026-12-05 | validation | hypotheses and labels, scored by the development baseline | scripts/baseline_dev.py |

The test split's hypotheses have not been scored by any model. Its first scoring is the sealed run of scripts/run_extension.py.
