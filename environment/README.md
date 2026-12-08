# Environment

Python 3.13.14 with six pinned packages, managed by uv (0.11.31 was used). The lockfile is `uv.lock`.

Setup on a fresh machine:

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

Data: SNLI 1.0 parquet files from the Hugging Face dataset `stanfordnlp/snli` at revision cdb5c3d5eed6ead6e5a341c8e56e669bb666725b (sha256 values in ../SOURCES.md). Put the three files `train-00000-of-00001.parquet`, `validation-00000-of-00001.parquet` and `test-00000-of-00001.parquet` in one directory and point `SNLI_DIR` at it; the default is the shared cache path on the original laptop.

No GPU, no network access and no credentials are needed once the data is present.
