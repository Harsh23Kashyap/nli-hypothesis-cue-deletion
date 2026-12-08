# Baseline fidelity

Sections Reported, Ours and Tolerance were written on 2026-12-05 before the baseline ran. Verdict was added after.

## Reported

Gururangan et al. (NAACL 2018), Table 2: on the SNLI test split, a fastText hypothesis-only classifier (word unigrams and bigrams) scores 67.0% accuracy and the majority class scores 34.3%. Footnote 2 says a logistic regression on word and character n-grams gave "similar results" but reports no number. The authors released no classifier code, outputs or checkpoints, so there is no released output to replay.

## Ours

- Classifier: logistic regression trained by stochastic gradient descent (scikit-learn 1.6.1 `SGDClassifier`, log loss, alpha 1e-6, 20 epochs, seed 0) on binary word unigram and bigram presence features. This is the footnote 2 family, not fastText, and it uses no character n-grams.
- Tokenizer: lowercase, regex `\w+|[^\w\s]`. The paper does not state its tokenizer.
- Training data: all 549,367 SNLI training hypotheses with a gold label (785 of 550,152 rows have none and are dropped). Premises are never read.
- Evaluation: the SNLI validation split (9,842 of 10,000 rows have a gold label), used as the development slice. The test split is not scored at this stage; it is kept for the sealed protocol.
- Majority class: the most common training label, scored on the same validation rows.

## Tolerance

- Hypothesis-only validation accuracy within 3.0 points of the reported 67.0, so 64.0 to 70.0. The width covers the change of split (validation, not test), the change of classifier and the unstated tokenizer.
- Majority-class validation accuracy within 1.5 points of 34.3.
- Ordering: hypothesis-only beats majority by at least 25 points (reported gap 32.7).
- Passing all three counts as "within tolerance". Failing the first while keeping the ordering is reported as a discrepancy and the protocol uses our measured accuracy as its reference, not 67.0.

## Verdict

Within tolerance on all three checks (run on 2026-12-05, `scripts/baseline_dev.py`, receipt `results/receipts/baseline-dev-1.json.gz`, output `results/baseline-dev/baseline-dev.json`):

| Measure | Reported (test) | Ours (validation, 9,842 rows) | Tolerance | Result |
|---|---|---|---|---|
| Hypothesis-only accuracy | 67.0% | 66.1% (6,510 of 9,842) | 64.0 to 70.0 | within |
| Majority class accuracy | 34.3% | 33.8% (3,329 of 9,842, label entailment) | 32.8 to 35.8 | within |
| Gap | 32.7 points | 32.3 points | at least 25 | within |

The run took 59.9 seconds of wall time, including a second unigram-only model (62.6%, 6,159 of 9,842) used only for the power calculation. scikit-learn warned that SGD reached its 20-epoch cap before its stopping tolerance on both models; the setting is kept as is and the same cap is used in every arm of the protocol. Label for these numbers: actual local execution, development slice only.
