# Findings

Paper: Gururangan et al., "Annotation Artifacts in Natural Language Inference Data", NAACL 2018 (arXiv 1803.02324). Data: SNLI 1.0 from Hugging Face `stanfordnlp/snli`, revision cdb5c3d5eed6ead6e5a341c8e56e669bb666725b.

## Primary result

Deleting the 60 top PMI words (20 per class) from every training and test hypothesis lowered hypothesis-only test accuracy to 61.88% (4,950 of 8,000 cohort rows). Deleting a frequency-matched set of 60 other words (`control_s0`) left it at 64.88% (5,190 of 8,000). The paired difference is 3.00 points, 95% bootstrap interval 2.18 to 3.75 points. McNemar: 637 rows correct only under the control and 397 correct only under the PMI deletion (1,034 discordant pairs, exact p = 8.3e-14). The sealed protocol called this outcome "supported": the target was at least 2.0 points with the interval above 0.

Evidence label: actual local execution, one run, first attempt, no amendment.

## Control and comparison arms

- No deletion (`full`): 65.36% (5,229 of 8,000).
- Two more frequency-matched control draws: `control_s1` 64.98%, `control_s2` 64.69%. Their differences from the PMI arm are 3.10 points (interval 2.29 to 3.88) and 2.81 points (interval 2.05 to 3.59). Every draw cleared the 2.0-point target.
- Majority class (label 0): 34.31% of the cohort.
- Text loss was comparable: the PMI deletion removed 3.92% of training tokens and the three controls removed 3.96%, 4.05% and 3.89%.

The control removes about the same amount of text and changes nothing else, so the 3.0-point gap is the cost of losing label-specific words rather than losing text. Even so, PMI deletion removes only 3.5 of the 31.1 points by which the full model beats the majority class: most of the hypothesis-only signal survives it.

## Mechanism check

On the 2,203 cohort rows that contain at least one PMI word, accuracy fell 11.4 points from `full` to `pmi`. On the other 5,797 rows it fell 0.47 points. The loss sits where the deleted words were, as the cue explanation predicts.

## Baseline check before the extension

On the SNLI validation split (9,842 rows), the reimplemented hypothesis-only model scored 66.1% (6,510 rows) against 33.8% for the majority class (3,329 rows). The paper's Table 2 reports 67.0% and 34.3% on SNLI. The paper used fastText; this package used a scikit-learn SGD logistic regression on unigram and bigram presence, which is the setup the paper's footnote 2 describes as comparable.

## Checks

- Separately implemented local validation: a validator written from the protocol and the raw data, without importing the training code, passed 41 of 41 checks, including recomputing the PMI word set (60 of 60), all accuracies, the interval and the McNemar counts. It rejected 7 of 7 deliberately corrupted inputs.
- Clean rerun: a second run gave identical predictions on 8,000 of 8,000 rows in each of the 5 arms.

## What failed or did not go as planned

- Every model, in the baseline and in all 5 arms, stopped at the 20-epoch SGD limit with a convergence warning. The setting was fixed before the seal and kept.
- Discordant pairs were 12.9% of the cohort, below the 20.5% assumed in the power check, so the interval came out narrower than planned. This does not change the outcome.
- The validator cannot see a wrong prediction changed to another wrong label, since accuracy is unchanged; it also does not reproduce the exact random control-word draws, which the protocol does not fix.

## Limits

- One classifier (linear, bag of unigrams and bigrams), one dataset (SNLI), one PMI cutoff (20 per class). Whether neural models such as those in the paper's Table 5 lose more or less is not tested.
- The bootstrap resamples hypotheses, but SNLI test hypotheses share premises, so the interval is likely somewhat too narrow.
- The rerun used the same virtual environment, not one rebuilt from the lockfile, so it shows determinism on this machine, not portability.
- Deleting words changes the training text too; the result is about retraining without these cues, not about how a model trained on full text reacts when they are removed.

## Unrun

- fastText 0.9.3, the paper's own classifier.
- MultiNLI (the paper's other dataset, in Tables 2 and 4) and the Section 3.2 length and overlap statistics.
- A rerun in an environment rebuilt from `environment/uv.lock`: `cd ./environment && uv sync --frozen`, then the runner into a new directory through `prt heavy`.
- A literature search for earlier studies that delete PMI words; the closest paper seen, Poliak et al. 2018, was not read.
