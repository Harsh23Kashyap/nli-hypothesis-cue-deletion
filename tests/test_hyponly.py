import json
import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import hyponly  # noqa: E402
import run_extension  # noqa: E402


def test_tokenize_lowercases_and_splits_punctuation():
    assert hyponly.tokenize("A dog, outside.") == ["a", "dog", ",", "outside", "."]


def test_pmi_ranks_class_specific_word_first():
    toks = [["nobody", "sits"]] * 30 + [["a", "dog", "sits"]] * 30 + [["a", "cat", "sits"]] * 30
    labels = np.array([2] * 30 + [0] * 30 + [1] * 30)
    table = hyponly.pmi_table(toks, labels, smoothing=1.0)
    assert max(table, key=lambda w: table[w][2]) == "nobody"
    assert table["sits"][2] < table["nobody"][2] - 1.0
    assert "nobody" in hyponly.top_pmi_words(table, 1)


def test_frequency_matched_words_avoid_targets_and_keep_size():
    doc_freq = {f"w{i}": i + 2 for i in range(200)}
    targets = ["w10", "w50", "w150"]
    picks = hyponly.frequency_matched_words(targets, doc_freq, seed=0)
    assert len(picks) == 3 and len(set(picks)) == 3
    assert not set(picks) & set(targets)
    assert picks == hyponly.frequency_matched_words(targets, doc_freq, seed=0)


def test_mask_removes_only_listed_words():
    assert hyponly.mask([["a", "no", "b", "no"]], ["no"]) == [["a", "b"]]


def test_paired_bootstrap_and_mcnemar_on_identical_arms():
    a = np.array([True, False, True, True])
    diff, lo, hi = hyponly.paired_bootstrap(a, a.copy(), reps=50)
    assert diff == lo == hi == 0.0
    assert hyponly.mcnemar_exact(a, a.copy()) == (0, 0, 1.0)


def test_majority_accuracy():
    acc, label = hyponly.majority_accuracy(np.array([1, 1, 0]), np.array([1, 0, 0, 0]))
    assert label == 1 and acc == 0.25


@pytest.mark.parametrize("diff,lo,hi,disc,want", [
    (0.03, 0.01, 0.05, 1000, "supported"), (0.0, -0.012, 0.012, 1000, "tie"),
    (-0.02, -0.03, -0.01, 1000, "reversed"), (0.015, 0.005, 0.025, 1000, "inconclusive"),
    (0.03, 0.01, 0.05, 399, "inconclusive")])
def test_classify(diff, lo, hi, disc, want):
    assert run_extension.classify(diff, lo, hi, disc) == want


def test_guard_needs_seal_and_new_output(tmp_path):
    pkg = tmp_path / "pkg"
    (pkg / "results").mkdir(parents=True)
    out = pkg / "results" / "ext"
    assert "no seal" in run_extension.guard(str(pkg), str(out))
    (pkg / "p.md").write_text("x")
    sys.path.insert(0, run_extension.TOOLKIT)
    from prt import integrity
    integrity.seal(str(pkg), ["p.md"])
    assert run_extension.guard(str(pkg), str(out)) is None
    out.mkdir()
    assert "refusing to overwrite" in run_extension.guard(str(pkg), str(out))
    (pkg / "p.md").write_text("changed")
    assert "seal check failed" in run_extension.guard(str(pkg), str(tmp_path / "new"))
    assert json.loads((pkg / "results" / "freeze.json").read_text())["files"]["p.md"]
