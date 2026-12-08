# Paper selection

Speed-first rule (1 Dec): at most 2 candidates, take the first that passes the feasibility gate. Candidate 1 passed, so candidate 2 was only screened.

## Candidate 1: Annotation Artifacts in Natural Language Inference Data

- Venue and year: NAACL-HLT 2018 (short papers), pages 107 to 112, DOI 10.18653/v1/N18-2017.
- Authors: Suchin Gururangan, Swabha Swayamdipta, Omer Levy, Roy Schwartz, Samuel R. Bowman, Noah A. Smith. Bowman is fifth of 6 authors; his listed affiliation is "Center for Data Science and Department of Linguistics, New York University" (arXiv source, realnli.tex). Co-authors are at University of Washington, Carnegie Mellon University and the Allen Institute for AI.
- Open access: https://arxiv.org/abs/1803.02324 (v2, CC BY 4.0) and https://aclanthology.org/N18-2017.pdf (CC BY 4.0).
- Code: the paper releases no code for its hypothesis-only classifier. It uses fastText (pip package `fasttext` 0.9.3, MIT License, LICENSE read at https://raw.githubusercontent.com/facebookresearch/fastText/main/LICENSE). Footnote 2 reports that a logistic regression with word and character n-gram features gave similar results, which scikit-learn (BSD-3-Clause) covers. The mechanism will be reimplemented, not copied.
- Data: SNLI 1.0, CC BY-SA 4.0 (license text in the Hugging Face dataset card for stanfordnlp/snli at revision cdb5c3d5eed6ead6e5a341c8e56e669bb666725b; the Stanford project page timed out on 2026-12-05). MultiNLI is a possible second dataset, not needed for the primary experiment.
- Feasibility gate:
  - Authorship: pass (Bowman is a co-author with an NYU affiliation).
  - Access: pass (open PDF and LaTeX source).
  - Artifact: pass with reimplementation (pip code, no compile step).
  - Data: pass (public SNLI, about 20 MB of parquet).
  - Compute fit: pass. Primary experiment is a hypothesis-only text classifier on 550,152 SNLI training hypotheses scored on the 10,000-row test split (split sizes from the dataset card; rows without a gold label are dropped and their count will be measured). A sparse n-gram linear model on CPU is estimated, conservatively, at under 10 minutes per run, so a run plus its clean rerun fits in 30 minutes. This is an estimate, not a measurement.
  - Scale: full scale; no reduction needed.
- Substance scores: scientific value 24/30, centrality 22/25 (Bowman created SNLI and co-authored this analysis of it), headroom 14/20, scale invariance 15/15, application and fit 9/10. Total 84/100.

## Candidate 2: BBQ: A hand-built bias benchmark for question answering

- Venue and year: Findings of ACL 2022, https://aclanthology.org/2022.findings-acl.165/. Bowman is listed as an author on that page with Alicia Parrish, Angelica Chen, Nikita Nangia, Vishakh Padmakumar, Jason Phang, Jana Thompson and Phu Mon Htut; affiliations not checked.
- Code and data: https://github.com/nyu-mll/BBQ, LICENSE file is Creative Commons Attribution 4.0 International.
- Feasibility gate: not completed. Its primary result scores question-answering models (UnifiedQA, RoBERTa, DeBERTa) over tens of thousands of examples, which is model inference rather than a dataset analysis, and candidate 1 already passed. No substance scores given.

## Chosen paper

Chosen paper: Annotation Artifacts in Natural Language Inference Data (Gururangan et al., NAACL 2018). It passed every gate item at full scale with pip code and public data, it sits on a dataset Bowman built, and its headline number (67.0% hypothesis-only accuracy on SNLI test against a 34.3% majority baseline, Table 2) can be checked on a laptop CPU without LLM generation.
