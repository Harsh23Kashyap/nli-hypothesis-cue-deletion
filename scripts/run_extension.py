"""Sealed extension run: PMI-word deletion against frequency-matched random deletion on SNLI test."""
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = "../../toolkit"
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, TOOLKIT)
import hyponly  # noqa: E402
from prt import integrity  # noqa: E402

TOP_K = 20
CONTROL_SEEDS = (0, 1, 2)
MODEL_SEED = 0
BOOT_REPS = 2000
MDE = 0.020
TIE_MARGIN = 0.015
COHORT_SIZE = 8000
COHORT_SEED = 0
DISCORDANT_FLOOR = 400


def guard(pkg, out_dir):
    """Stop unless the seal exists and matches, and the output directory is new."""
    seal = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(seal):
        return "no seal at results/freeze.json"
    changed = integrity.check_seal(pkg)
    if changed:
        return "seal check failed: " + "; ".join(changed)
    if os.path.exists(out_dir):
        return f"refusing to overwrite {out_dir}"
    return None


def classify(diff, lo, hi, discordant):
    if discordant < DISCORDANT_FLOOR:
        return "inconclusive"
    if diff >= MDE and lo > 0:
        return "supported"
    if lo >= -TIE_MARGIN and hi <= TIE_MARGIN:
        return "tie"
    if hi < 0:
        return "reversed"
    return "inconclusive"


def main(out_dir, pkg=PKG):
    problem = guard(pkg, out_dir)
    if problem:
        sys.exit(problem)
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    t0 = time.time()
    train_text, y_train = hyponly.load_split("train")
    test_text, y_test = hyponly.load_split("test")
    cohort = np.sort(np.random.default_rng(COHORT_SEED).permutation(len(y_test))[:COHORT_SIZE])
    np.save(os.path.join(out_dir, "cohort_indices.npy"), cohort, allow_pickle=False)
    test_text, y_test = [test_text[i] for i in cohort], y_test[cohort]
    train_tok = [hyponly.tokenize(t) for t in train_text]
    test_tok = [hyponly.tokenize(t) for t in test_text]
    table = hyponly.pmi_table(train_tok, y_train)
    pmi_words = hyponly.top_pmi_words(table, TOP_K)
    doc_freq = hyponly.document_frequency(train_tok)
    word_sets = {"full": [], "pmi": pmi_words}
    for s in CONTROL_SEEDS:
        word_sets[f"control_s{s}"] = hyponly.frequency_matched_words(pmi_words, doc_freq, seed=s)
    with integrity.open_new(os.path.join(out_dir, "word_sets.json")) as f:
        json.dump(word_sets, f, indent=1)

    correct, removed = {}, {}
    n_train_tokens = sum(len(t) for t in train_tok)
    for arm, words in word_sets.items():
        tr, te = hyponly.mask(train_tok, words), hyponly.mask(test_tok, words)
        pred = hyponly.fit_predict(tr, y_train, te, seed=MODEL_SEED)
        np.save(os.path.join(out_dir, f"pred_{arm}.npy"), pred, allow_pickle=False)
        correct[arm] = pred == y_test
        removed[arm] = 1 - sum(len(t) for t in tr) / n_train_tokens
        integrity.append_progress(progress, {"arm": arm, "accuracy": float(correct[arm].mean()),
                                             "train_tokens_removed": removed[arm], "seconds": round(time.time() - t0, 1)})

    maj_acc, maj_label = hyponly.majority_accuracy(y_train, y_test)
    diff, lo, hi = hyponly.paired_bootstrap(correct["control_s0"], correct["pmi"], BOOT_REPS, seed=0)
    b, c, p = hyponly.mcnemar_exact(correct["control_s0"], correct["pmi"])
    secondary = {}
    for s in CONTROL_SEEDS[1:]:
        d2, l2, h2 = hyponly.paired_bootstrap(correct[f"control_s{s}"], correct["pmi"], BOOT_REPS, seed=0)
        secondary[f"control_s{s}_minus_pmi"] = {"diff": d2, "ci95": [l2, h2]}
    pmi_set = set(pmi_words)
    touched = np.array([bool(pmi_set & set(t)) for t in test_tok])
    drop = correct["full"].astype(float) - correct["pmi"].astype(float)
    record = {
        "n_train": int(len(y_train)), "n_test": int(len(y_test)), "top_k_per_class": TOP_K,
        "n_pmi_words": len(pmi_words), "accuracy": {k: float(v.mean()) for k, v in correct.items()},
        "majority": {"label": maj_label, "accuracy": maj_acc},
        "train_tokens_removed": removed,
        "primary": {"name": "accuracy(control_s0) minus accuracy(pmi)", "diff": diff, "ci95": [lo, hi],
                    "mcnemar_control_only_correct": b, "mcnemar_pmi_only_correct": c, "mcnemar_p": p,
                    "discordant_pairs": b + c, "outcome": classify(diff, lo, hi, b + c)},
        "secondary": secondary,
        "mechanism_check": {
            "test_with_pmi_word": int(touched.sum()), "test_without_pmi_word": int((~touched).sum()),
            "drop_full_to_pmi_with_word": float(drop[touched].mean()) if touched.any() else None,
            "drop_full_to_pmi_without_word": float(drop[~touched].mean()) if (~touched).any() else None},
        "seconds": round(time.time() - t0, 1),
    }
    with integrity.open_new(os.path.join(out_dir, "extension.json")) as f:
        json.dump(record, f, indent=1)
    print(json.dumps(record["primary"], indent=1))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: run_extension.py <new output directory>")
    main(os.path.abspath(sys.argv[1]))
