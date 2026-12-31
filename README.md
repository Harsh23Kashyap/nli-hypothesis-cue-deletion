# Hypothesis-only SNLI without its top PMI words

[Open the study and case explorer](https://harsh23kashyap.github.io/nli-hypothesis-cue-deletion/)


An independent study of "Annotation Artifacts in Natural Language Inference Data" (Gururangan, Swayamdipta, Levy, Schwartz, Bowman and Smith, NAACL 2018, arXiv 1803.02324). The paper showed that a classifier reading only the hypothesis of an SNLI pair, never the premise, scores 67.0% on the test split against 34.3% for the majority class, and listed the words most tied to each label by PMI.

## Question

If the 20 top PMI words per class are deleted from every hypothesis and the hypothesis-only model is retrained, does accuracy fall by more than when 60 frequency-matched other words are deleted?

## Finding

- PMI deletion: 61.88% (4,950 of 8,000 test rows).
- Frequency-matched control deletion: 64.88% (5,190 of 8,000).
- Paired difference: 3.00 points, 95% bootstrap interval 2.18 to 3.75. McNemar: 637 rows correct only under the control, 397 only under PMI deletion, exact p = 8.3e-14. The sealed protocol's target (at least 2.0 points, interval above 0) was met.
- Two more control draws gave differences of 3.10 and 2.81 points.
- No deletion: 65.36%. Majority class: 34.31%. The PMI deletion removes 3.5 of the 31.1 points the model gains over the majority class, so most of the hypothesis-only signal survives it.
- The loss sits on rows that contained a PMI word: 11.4 points on those 2,203 rows, 0.47 points on the other 5,797.

Full numbers, checks and failures are in [FINDINGS.md](FINDINGS.md); each claim and its evidence pointer is in [CLAIMS.md](CLAIMS.md).

## What was reproduced, extended and built

- Reproduced: the SNLI hypothesis-only baseline, on the validation split only (66.1%, 6,510 of 9,842 rows, against 33.8% for the majority class; Table 2 gives 67.0% and 34.3% on test). The paper used fastText; this package uses a scikit-learn SGD logistic regression on unigram and bigram presence, which the paper's footnote 2 says gave similar results.
- Extended and measured: the PMI deletion experiment above, under a protocol sealed before the test split was scored (PROTOCOL.md, results/freeze.json).
- Built: a static website (website/) that lists 8 test hypotheses, marks the deleted PMI words and control words in each, compares the arms and exports a case sheet as JSON.

## Install and run

Python 3.13 and uv. The SNLI 1.0 parquet files come from the Hugging Face dataset `stanfordnlp/snli` at revision cdb5c3d5eed6ead6e5a341c8e56e669bb666725b (sha256 values in SOURCES.md); set `SNLI_DIR` to the folder that holds them.

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python scripts/baseline_dev.py <new output dir>
environment/.venv/bin/python scripts/run_extension.py <new output dir>
environment/.venv/bin/python validate/validate_extension.py results/extension/run-1 <new output json>
```

The extension run took 137 s on a laptop CPU. A rerun into a new directory should give the same predictions; results/rerun.json records the comparison.

Website:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

## Evidence labels

- Baseline and extension: actual local execution, one run each, first attempt, no amendment.
- Validator: separately implemented local validation (41 of 41 checks passed; 7 of 7 corrupted inputs rejected).
- Rerun: clean rerun in the same virtual environment (8,000 of 8,000 predictions equal in each of 5 arms).
- Website: locally QA checked (39 of 39 checks). Awaiting deployment.
- fastText, MultiNLI and a rerun from a rebuilt environment: unrun.

## Limits

- One linear bag-of-ngrams model, one dataset, one PMI cutoff. The paper's neural models are not tested.
- The model is retrained after deletion, so it can shift weight to correlated words; 3.0 points is the cost after retraining, not how much a model trained on full text relies on these words.
- The bootstrap treats hypotheses as independent, but SNLI test hypotheses share premises, so the interval is probably somewhat narrow.
- Every model stopped at the 20-epoch SGD limit with a convergence warning.

## Licenses and credits

Our code is MIT (LICENSE). SNLI is CC BY-SA 4.0. The paper is CC BY 4.0. See DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap.

An independent study of Annotation Artifacts in Natural Language Inference Data; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
