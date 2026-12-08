# tests

`test_hyponly.py` has 12 unit tests for tokenizing, PMI ranking, control word draws, masking, the bootstrap and McNemar, majority accuracy, the outcome rule and the run guard. They need no data download.

```
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
```
