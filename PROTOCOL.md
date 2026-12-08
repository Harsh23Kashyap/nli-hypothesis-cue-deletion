# Protocol: do the top PMI words carry the hypothesis-only accuracy on SNLI?

## Status at registration

UNRUN; locally frozen on 2026-12-05 by `python3 -m prt seal`, which hashes this file, the runner, the shared module, the tests and the lockfile into `results/freeze.json`. Before the seal only the SNLI validation split was scored (BASELINE_FIDELITY.md, results/exposure-ledger.md). No model has scored a test hypothesis.

## Question

Gururangan et al. (NAACL 2018) list high-PMI words per class (Table 4) as one cause of the 67.0% hypothesis-only accuracy on SNLI (Table 2), but they do not measure how much accuracy those words carry. Does deleting them cost more accuracy than deleting other words of the same frequency?

## Hypothesis

If the hypothesis-only accuracy comes mainly from a small set of label-specific words, deleting the top 20 PMI words per class from every training and test hypothesis lowers test accuracy by at least 2.0 points more than deleting a frequency-matched random word set of the same size. Frequency matching removes about the same amount of text, so the difference isolates label specificity from text loss.

## Data

SNLI 1.0, Hugging Face `stanfordnlp/snli` revision cdb5c3d5eed6ead6e5a341c8e56e669bb666725b (CC BY-SA 4.0; sha256 values in SOURCES.md). Training: the 549,367 training rows with a gold label, hypotheses only. Rows with label -1 are dropped in every split.

## Evaluation cohort

Rule fixed now: from the 9,824 test rows with a gold label, in file order, take the first 8,000 positions of `numpy.random.default_rng(0).permutation(9824)`, sorted. The indices are saved in the run directory as `cohort_indices.npy`. 8,000 is the smallest round size above the 7,876 rows that the precision floor needs (Analysis plan). The development slice used before the seal was the validation split (9,842 rows); it is not part of the cohort.

## Methods

- Tokenizer: lowercase, regex `\w+|[^\w\s]` (`src/hyponly.py`).
- PMI: per-hypothesis word presence counts by class on the training split, add-100 smoothing on every word and class cell, as in the paper's Section 3.1. The top 20 words per class are taken (ties broken alphabetically) and their union is the PMI set; its size is recorded.
- Control sets: for each PMI word, in alphabetical order, an unused non-PMI word with training document frequency of at least 2 is drawn uniformly from the 10 nearest unused words in log document frequency. Three control sets use draw seeds 0, 1 and 2.
- Arms: `full` (no deletion), `pmi`, `control_s0`, `control_s1`, `control_s2`. Each arm deletes its word set from every training and cohort hypothesis, then trains the same classifier from scratch: binary word unigram and bigram presence, scikit-learn `SGDClassifier` with log loss, alpha 1e-6, 20 epochs, model seed 0. This is the configuration that passed the baseline check.
- Runner: `scripts/run_extension.py <new run directory>`. It exits without writing if the seal is missing or changed or the directory exists. It writes `word_sets.json`, one prediction file per arm, `progress.jsonl` and `extension.json`. It is started through `prt heavy` with a gzip receipt.

## Control

`control_s0`: deletion of the same number of words, matched on training document frequency, trained and scored identically. It is the strongest equally informed control available here: it removes the same amount of training text and keeps every other setting fixed, so it differs from `pmi` only in which words are chosen.

## Primary endpoint

Paired accuracy difference on the 8,000-row cohort: accuracy(`control_s0`) minus accuracy(`pmi`). Numerical target: at least 0.020 (2.0 points) with the 95% interval above 0.

## Analysis plan

- Independent unit: one test hypothesis. SNLI test hypotheses are written for shared premises, so rows sharing a premise are correlated; the bootstrap resamples rows, not premises, and this is a stated limitation of the interval.
- Interval: paired bootstrap over cohort rows, 2,000 resamples, seed 0, percentile 95% interval. Exact McNemar test on discordant pairs reported beside it.
- Discriminating-power check (run on the development slice before the seal): the bigram and unigram hypothesis-only models disagree in correctness on 20.5% of validation rows (results/baseline-dev/baseline-dev.json), taken as the expected discordant fraction between arms. With that fraction the standard error of a paired difference is sqrt(0.205 / n). At n = 8,000 the 95% half-width is 0.99 points and the minimum detectable effect at 80% power and two-sided alpha 0.05 is 1.42 points, below the 2.0-point target. If the discordant fraction is 0.30 instead, the half-width is 1.20 points and the minimum detectable effect 1.71 points, still below 2.0. The same check confirms the design shows the paper's ordering: on validation the hypothesis-only model beats the majority class by 32.3 points, far beyond any interval at this size.
- Precision floor: 95% half-width at most 1.0 point at the measured 0.205 discordant fraction, which needs n of at least 1.96^2 x 0.205 / 0.01^2 = 7,876 rows; the cohort uses 8,000.
- Design change made at this check: the tie margin was first set at plus or minus 1.0 point (IDEAS.md). At a 0.99-point half-width a tie would then need a point difference within 0.01 points of zero, which the design could almost never show. The margin is widened to plus or minus 1.5 points before the seal.
- Discordant-pair floor: fewer than 400 discordant pairs makes the result inconclusive (expected about 1,640 at 20.5%).
- Outcomes, fixed now: supported if the difference is at least 0.020 and the interval's lower end is above 0; tie if the whole interval lies within plus or minus 0.015; reversed if the interval's upper end is below 0; otherwise inconclusive. Implemented in `classify` in the runner and covered by the tests.

## Secondary measures

- The same difference against `control_s1` and `control_s2`, with intervals, to show how much the conclusion depends on one random draw.
- Accuracy of all five arms and the majority class on the cohort.
- Mechanism check: the drop from `full` to `pmi` on cohort rows that contain at least one PMI word, against rows that contain none. The mechanism predicts the drop concentrates in the rows with a PMI word; a drop of similar size in rows with none would mean the deletion acts through retraining noise rather than the deleted cues.
- Share of training tokens removed per arm, to check that frequency matching kept text loss comparable.

## Costs

Five CPU trainings on 549,367 hypotheses. The development run trained two such models in 59.9 seconds, so about 3 minutes is expected (estimate). No GPU, no network, no paid service.

## Rerun tolerance

A clean rerun in a fresh environment from `uv.lock` must reproduce the PMI word set and control word sets exactly, the cohort indices exactly, and each arm's accuracy within 0.002 (16 of 8,000 rows), since SGD on the same seed and library versions is expected to be deterministic on one machine but may differ across BLAS builds. The primary outcome label must match.

## Failure handling

- The runner refuses to run on a changed seal or an existing directory. A failed or crashed run keeps its directory and receipt; a new attempt uses a new directory and an AMENDMENT-1.md stating the cause.
- If a frequency-matched draw cannot be made (an empty candidate window), the run stops; the fix is an amendment, not an edit to the sealed runner.
- If the share of training tokens removed by `control_s0` differs from `pmi` by more than a factor of 2, the primary result is still reported but labelled as confounded by text loss.

## Validation scope

A separate validator, written later by a different agent without importing `src/hyponly.py` or the runner, recomputes accuracies, the paired difference and the McNemar counts from the saved prediction files and the test labels, and checks the cohort rule. It does not retrain models. Table 5 of the paper (DAM, ESIM, DIIN) is out of scope.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py ./results/extension/run-1`
- fastText 0.9.3, the paper's own classifier, was not installed or run.
- MultiNLI rows of Table 2 and Table 4, and the Section 3.2 length and containment statistics.
- A literature search for prior PMI-word deletion studies.
