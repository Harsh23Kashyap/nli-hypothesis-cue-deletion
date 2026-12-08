# Ideas

## Candidates

1. PMI-word deletion against a frequency-matched control. Rank words by PMI per class on training hypotheses (the paper's own Table 4 recipe, add-100 smoothing), delete the top 20 per class from every training and test hypothesis, retrain, and compare test accuracy with a run that deletes the same number of random words matched on training document frequency. Measures how much of the hypothesis-only accuracy the listed cues carry. Cost: four CPU training runs.
2. Length-only classifier. Predict the label from hypothesis token count alone and report how far above the majority class it gets. Cheap, but it measures a cue the paper already plots in Figure 1 and gives one number with no causal contrast.
3. Seed variance of Table 2. Retrain the hypothesis-only model with several seeds and report the spread. Useful as context for any later difference, but it tests no mechanism.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is Poliak et al. (2018), "Hypothesis only baselines for natural language inference" (*SEM 2018, cited by Gururangan et al. as parallel work); its content was not read, so whether it runs a PMI-word deletion is unknown. Within the source paper, Section 5 discusses removing examples, not words, and reports no deletion numbers.

## Chosen hypothesis

Candidate 1. Mechanism: if the hypothesis-only accuracy comes mainly from a small set of label-specific words, then deleting exactly those words should remove much more accuracy than deleting other words of the same frequency, because frequency-matched deletion removes the same amount of text without removing the label-specific signal.

Prediction: on the SNLI test examples with a gold label, accuracy after deleting the top 20 PMI words per class is at least 2.0 points lower than accuracy after deleting a frequency-matched random word set of the same size.

Outcomes that can be told apart:
- Supported: the paired difference (control accuracy minus PMI-deleted accuracy) is at least 2.0 points and its 95% interval excludes 0.
- Tie: the 95% interval lies inside plus or minus 1.0 point. (Widened to 1.5 points in PROTOCOL.md after the power check; see its Analysis plan.)
- Reversed: the interval lies wholly below 0 (PMI deletion costs less than random deletion).
- Anything else is inconclusive.
