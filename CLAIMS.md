# Claims

Every sentence and number intended for the site or the email. Evidence paths are relative to the package; full detail in claims.json.

## C1

Deleting the 60 top PMI words (20 per class) from every SNLI training and test hypothesis lowered hypothesis-only test accuracy to 61.88% (4,950 of 8,000 rows); deleting 60 frequency-matched other words left it at 64.88% (5,190 of 8,000).

- Label: actual local execution
- Evidence: results/extension/run-1/extension.json#/accuracy/pmi, results/extension/run-1/extension.json#/accuracy/control_s0, results/extension/run-1/extension.json#/n_test, results/extension/run-1/extension.json#/n_pmi_words

## C2

The paired difference is 3.00 points, 95% bootstrap interval 2.18 to 3.75 points, which meets the protocol's sealed target of at least 2.0 points with the interval above 0.

- Label: actual local execution
- Evidence: results/extension/run-1/extension.json#/primary/diff, results/extension/run-1/extension.json#/primary/ci95, results/extension/run-1/extension.json#/primary/outcome, PROTOCOL.md, results/freeze.json

## C3

McNemar: 637 rows correct only under the control and 397 correct only under the PMI deletion (1,034 discordant pairs, exact p = 8.3e-14).

- Label: actual local execution
- Evidence: results/extension/run-1/extension.json#/primary/mcnemar_control_only_correct, results/extension/run-1/extension.json#/primary/mcnemar_pmi_only_correct, results/extension/run-1/extension.json#/primary/discordant_pairs, results/extension/run-1/extension.json#/primary/mcnemar_p

## C4

With no deletion the model scored 65.36% (5,229 of 8,000) and the majority class 34.31%, so PMI deletion removes 3.5 of the 31.1 points by which the model beats the majority class.

- Label: actual local execution
- Evidence: results/extension/run-1/extension.json#/accuracy/full, results/extension/run-1/extension.json#/majority/accuracy

## C5

Two more frequency-matched control draws scored 64.98% and 64.69%, differences from the PMI arm of 3.10 points (interval 2.29 to 3.88) and 2.81 points (interval 2.05 to 3.59).

- Label: actual local execution
- Evidence: results/extension/run-1/extension.json#/accuracy/control_s1, results/extension/run-1/extension.json#/accuracy/control_s2, results/extension/run-1/extension.json#/secondary

## C6

The PMI deletion removed 3.92% of training tokens and the three controls removed 3.96%, 4.05% and 3.89%.

- Label: actual local execution
- Evidence: results/extension/run-1/extension.json#/train_tokens_removed

## C7

On the 2,203 cohort rows containing a PMI word, accuracy fell 11.4 points from no deletion to PMI deletion; on the other 5,797 rows it fell 0.47 points.

- Label: actual local execution
- Evidence: results/extension/run-1/extension.json#/mechanism_check

## C8

On the SNLI validation split (9,842 rows) the reimplemented hypothesis-only model scored 66.1% against 33.8% for the majority class; the paper's Table 2 reports 67.0% and 34.3%.

- Label: actual local execution
- Evidence: results/baseline-dev/baseline-dev.json#/hyp_only_unigram_bigram_accuracy, results/baseline-dev/baseline-dev.json#/majority_accuracy, SOURCES.md

## C9

A validator written separately from the protocol and raw data passed 41 of 41 checks and rejected 7 of 7 corrupted inputs.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests

## C10

A clean rerun gave identical predictions on 8,000 of 8,000 rows in each of the 5 arms.

- Label: clean rerun
- Evidence: results/rerun.json#/matched

## C11

Every model stopped at the 20-epoch SGD limit with a convergence warning; the setting was fixed before the seal and kept.

- Label: actual local execution
- Evidence: results/extension-run-1.log, results/baseline-dev-run.log

## C12

Not run: the paper's fastText classifier, MultiNLI, and a rerun in an environment rebuilt from the lockfile.

- Label: unrun
- Evidence: PROTOCOL.md
