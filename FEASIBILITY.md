# Feasibility

## Tools

| Tool | Version | Source |
|---|---|---|
| Python | 3.13.14 | uv-managed interpreter |
| uv | 0.11.31 | Homebrew |
| numpy | 2.2.6 | PyPI wheel |
| pandas | 2.2.3 | PyPI wheel |
| pyarrow | 20.0.0 | PyPI wheel |
| scikit-learn | 1.6.1 | PyPI wheel |
| scipy | 1.15.3 | PyPI wheel |
| pytest | 8.3.5 | PyPI wheel |

fastText 0.9.3 was not installed. The paper's footnote 2 says a logistic regression on n-grams gave similar results, so the baseline uses scikit-learn and skips a compiled extension.

## Install commands used

```
cd environment
uv init --bare --name study-env --python 3.12 .
uv add numpy==2.2.6 pandas==2.2.3 pyarrow==20.0.0 scikit-learn==1.6.1 scipy==1.15.3 pytest==8.3.5
```

uv resolved the interpreter to 3.13.14 (the `requires-python` floor is 3.12). Lockfile: `environment/uv.lock`, sha256 5bd92155ba07ff4ea7466daf750119aea088448d2a191b5887625a5e3807043c. The virtual environment is 319 MB.

## Inputs

SNLI 1.0 parquet, Hugging Face `stanfordnlp/snli` revision cdb5c3d5eed6ead6e5a341c8e56e669bb666725b, read from the shared cache. Sha256 values are in SOURCES.md. Row counts measured on 2026-12-05:

| Split | Rows | Rows with a gold label |
|---|---|---|
| train | 550,152 | 549,367 |
| validation | 10,000 | 9,842 |
| test | 10,000 | 9,824 |

The test count with a gold label, 9,824, matches the SNLI 1.0 test size usually reported.

## Preflight

- `uv run python` imported all six packages and read all three splits.
- Unit tests: `.venv/bin/python -m pytest -q tests` gave 12 passed of 12.
- Compute: the development baseline (two models on 549,367 training hypotheses) took 59.9 seconds of wall time through the heavy-job lock. The protocol trains five models, so it should take about 3 minutes; this is an estimate from that one run.
