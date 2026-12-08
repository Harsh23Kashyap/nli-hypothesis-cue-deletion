# Gap

## Demonstrated

Gururangan et al. (NAACL 2018) train a fastText classifier on SNLI hypotheses alone and reach 67.0% test accuracy against a 34.3% majority class (Table 2); on MultiNLI the numbers are 53.9% and 52.3% against about 35%. They then show two kinds of cue behind this: words with high PMI for one class (Table 4, for example "nobody", "sleeping" and "no" for contradiction, "outdoors" and "animal" for entailment) and hypothesis length (Figure 1, Section 3.2). Test items the hypothesis-only model gets right ("Easy") are much easier for three premise-aware models than the rest (Table 5, DAM on SNLI 92.4% Easy against 69.4% Hard). Assumptions: one classifier family, one run with no reported seed or variance, and a crowdsourced dataset whose labels are taken as given.

## Reproducible here

- Table 2 SNLI row on CPU from public parquet files: yes, with a footnote 2 style logistic regression in place of fastText.
- Table 4 PMI words and the Section 3.2 length and containment statistics: yes, counting only.
- Table 5 (retraining DAM, ESIM, DIIN): not in this package's time box; they are GPU neural models.

## Weakness

The paper lists the top PMI words and the length differences as cues, but never measures how much of the 67.0% each cue carries. Table 4 shows that the cues exist; it does not show that removing them removes the hypothesis-only advantage. A reader cannot tell from the paper whether a few dozen high-PMI words account for most of the gap above the majority class, or whether the signal is spread across thousands of weak features so that deleting the listed words changes little. The paper also reports one run with no variance, so a small change in accuracy could not be read against noise.

## Prior work

Not searched at quick depth. The paper's own Section 5 says filtering Easy examples does not leave an artifact-free set, because removing contradictions that contain "no" turns "no" into a cue for the other classes. That observation is about dataset filtering, not about deleting words from the classifier's input, so it does not settle the question above. Poliak et al. (2018), "Hypothesis only baselines for natural language inference" (*SEM 2018), is described in the source paper as work done in parallel that "uncovered similar annotation biases across multiple NLI datasets"; whether it deletes PMI words was not checked.

## Outcomes

- Useful: deleting the top PMI words cuts hypothesis-only test accuracy by at least 2.0 points more than deleting the same number of frequency-matched random words, which ties the accuracy gap to the listed cues.
- Tie: the two deletions cost about the same accuracy (difference inside the preregistered margin), which says the listed words are no more important than other words of the same frequency.
- Failure: the pipeline does not reproduce the reported ordering on the development slice, or the control cannot be frequency-matched.
