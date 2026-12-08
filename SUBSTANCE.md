# Substance

## What an expert learns

On SNLI, retraining a linear hypothesis-only model without the paper's 60 top PMI words costs 3.0 points of accuracy (interval 2.2 to 3.8, 8,000 test rows) more than removing 60 frequency-matched words, yet the model still beats the majority class by 27.6 of its original 31.1 points, so the Table 4 words are a real but small part of the artifact signal.

## Strongest objection

The deletion is done before retraining, so a linear bag-of-ngrams model can shift weight to other correlated words and bigrams; a small drop may understate how much the original model relied on the PMI words, and the result says nothing about the neural models in the paper's Table 5. The interval also treats hypotheses as independent although test hypotheses share premises.

## Auditor verdict

Accept. All 12 claims resolve to their evidence (results/ JSON pointers, run logs, PROTOCOL.md) and the display values match the stored numbers; the independent validator passed 41 of 41 checks and rejected 7 of 7 corruptions, and the clean rerun matched 8,000 of 8,000 predictions in each of 5 arms. The result is narrow (one linear model, one dataset) but it answers a question the paper leaves open with a sealed, frequency-matched control, so it is not thin.
