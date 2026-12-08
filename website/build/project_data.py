"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed.

Run with the package environment (environment/.venv/bin/python): the case list reads the SNLI parquet files.
"""
import hashlib
import json
import os
import re
import sys

import numpy as np
import pandas as pd

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SHARED = os.path.abspath(os.path.join(PKG, "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = os.path.join(PKG, "results", "extension", "run-1")
ARMS = ["full", "pmi", "control_s0", "control_s1", "control_s2"]
LABEL_NAMES = ["entailment", "neutral", "contradiction"]
sys.path.insert(0, os.path.join(PKG, "src"))
import hyponly  # noqa: E402


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def resolve(rel):
    """Validation inputs under cache/ live in the shared cache beside the projects folder."""
    local = os.path.join(PKG, rel)
    return local if os.path.exists(local) else os.path.join(SHARED, rel)


def check_validations():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(resolve(rel)) == digest, f"{rel} changed after {name}"


def load_split(name):
    df = pd.read_parquet(resolve(f"cache/datasets/snli-hf-cdb5c3d/{name}-00000-of-00001.parquet"))
    return df[df.label.isin(hyponly.LABELS)].reset_index(drop=True)


def cue_classes(train, k, pmi_words):
    """The class whose top-k PMI list holds each deleted word, recomputed from the training split."""
    tokens = [hyponly.tokenize(t) for t in train.hypothesis]
    table = hyponly.pmi_table(tokens, np.asarray(train.label, dtype=int))
    out = {}
    for y in hyponly.LABELS:
        for w in sorted(table, key=lambda w: (-table[w][y], w))[:k]:
            out.setdefault(w, []).append(LABEL_NAMES[y])
    assert sorted(out) == sorted(pmi_words), "PMI word set does not match word_sets.json"
    return out


def pick_cases(test, cohort, preds, pmi_set):
    """Fixed rule, first rows in cohort order: 4 where only the PMI arm lost the answer, 2 where only the PMI arm got it,
    2 with no PMI word where every arm agrees. Rows with digits are skipped so the page shows no unbacked numbers."""
    gold = np.asarray(test.label, dtype=int)[cohort]
    rules = [
        ("cue lost", 4, lambda i, has: has and preds["full"][i] == gold[i] and preds["control_s0"][i] == gold[i] and preds["pmi"][i] != gold[i]),
        ("cue gained", 2, lambda i, has: has and preds["control_s0"][i] != gold[i] and preds["pmi"][i] == gold[i]),
        ("no cue word", 2, lambda i, has: not has and len({int(preds[a][i]) for a in ARMS}) == 1),
    ]
    cases = []
    for kind, n, rule in rules:
        taken = 0
        for i, row in enumerate(cohort):
            hyp = test.hypothesis[row]
            if re.search(r"\d", hyp + test.premise[row]):
                continue
            toks = hyponly.tokenize(hyp)
            has = any(t in pmi_set for t in toks)
            if rule(i, has):
                cases.append({"kind": kind, "cohort_position": i, "premise": test.premise[row], "hypothesis": hyp,
                              "tokens": toks, "gold": LABEL_NAMES[gold[i]],
                              "predictions": {a: LABEL_NAMES[int(preds[a][i])] for a in ARMS}})
                taken += 1
                if taken == n:
                    break
        assert taken == n, f"only {taken} cases for {kind}"
    return cases


def main():
    check_validations()
    ext = json.load(open(os.path.join(RUN, "extension.json")))
    words = json.load(open(os.path.join(RUN, "word_sets.json")))
    cohort = np.load(os.path.join(RUN, "cohort_indices.npy"), allow_pickle=False)
    preds = {a: np.load(os.path.join(RUN, f"pred_{a}.npy"), allow_pickle=False) for a in ARMS}
    test, train = load_split("test"), load_split("train")
    cues = cue_classes(train, ext["top_k_per_class"], words["pmi"])
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "accuracy": ext["accuracy"],
        "majority_accuracy": ext["majority"]["accuracy"],
        "n_test": ext["n_test"],
        "primary": {k: ext["primary"][k] for k in ("diff", "ci95", "outcome")},
        "pmi_words": cues,
        "control_words": words["control_s0"],
        "cases": pick_cases(test, cohort, preds, set(words["pmi"])),
        "data_source": "SNLI 1.0 test split, Hugging Face stanfordnlp/snli revision cdb5c3d5eed6ead6e5a341c8e56e669bb666725b, CC BY-SA 4.0",
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(data["cases"]), "cases")


if __name__ == "__main__":
    main()
