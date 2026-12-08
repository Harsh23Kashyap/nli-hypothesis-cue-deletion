# src

`hyponly.py` holds the shared code: SNLI loading (from `SNLI_DIR`), tokenizing, the PMI table with add-100 smoothing, frequency-matched control word draws, word masking, the hypothesis-only SGD logistic regression on unigram and bigram presence, the paired bootstrap and the exact McNemar test.

It is a library; run it through `scripts/` or `tests/`. It is one of the sealed files listed in `results/freeze.json`, so do not edit it.
