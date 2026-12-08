"""Independent validator for the sealed extension run.

Written from PROTOCOL.md, the saved run outputs and the SNLI parquet files only.
It does not import src/hyponly.py or scripts/run_extension.py and does not retrain.
Usage: validate_extension.py <run dir> <output json>
"""
import copy
import hashlib
import json
import math
import os
import re
import sys

import numpy as np
import pandas as pd
from scipy.stats import binomtest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("SNLI_DIR") or os.path.join(PKG, "..", "..", "cache", "datasets", "snli-hf-cdb5c3d")
# sha256 values recorded in SOURCES.md
DATA_SHA = {
    "train-00000-of-00001.parquet": "ef9a7b25d97390a62aeda7abe26aec8640600f50b818eaeb9107097d60ac6620",
    "test-00000-of-00001.parquet": "4696deda851c4d2385f26b58f2e13f9ed9f08ea7b42a3f4c2b97a9d08448878c",
}
ARMS = ["full", "pmi", "control_s0", "control_s1", "control_s2"]
TOKEN = re.compile(r"\w+|[^\w\s]")
TOP_K, SMOOTH = 20, 100
COHORT_N, COHORT_SEED, BOOT, BOOT_TOL = 8000, 0, 2000, 0.003
MDE, TIE, FLOOR = 0.020, 0.015, 400


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_split(name):
    df = pd.read_parquet(os.path.join(DATA, f"{name}-00000-of-00001.parquet"))
    df = df[df["label"] != -1]
    return [TOKEN.findall(t.lower()) for t in df["hypothesis"]], df["label"].to_numpy()


def train_facts():
    """Everything the validator needs from the training split, computed once."""
    tok, y = load_split("train")
    classes = sorted(set(y.tolist()))
    counts = {k: {} for k in classes}
    df = {}
    for words, k in zip(tok, y):
        for w in set(words):
            counts[k][w] = counts[k].get(w, 0) + 1
            df[w] = df.get(w, 0) + 1
    vocab = sorted(df)
    # within one class, PMI(w, k) = log p(w, k) / (p(w) p(k)) ranks words by (c(w,k)+s) / (c(w)+s*K)
    pmi = set()
    for k in classes:
        score = {w: math.log((counts[k].get(w, 0) + SMOOTH) / (df[w] + SMOOTH * len(classes))) for w in vocab}
        pmi |= set(sorted(vocab, key=lambda w: (-score[w], w))[:TOP_K])
    n_tok = sum(len(t) for t in tok)
    tok_count = {}
    for words in tok:
        for w in words:
            tok_count[w] = tok_count.get(w, 0) + 1
    values, freq = np.unique(y, return_counts=True)
    return {"n_train": len(y), "pmi": pmi, "df": df, "n_tok": n_tok, "tok_count": tok_count,
            "majority": int(values[np.argmax(freq)])}


def bootstrap(a, b):
    rng = np.random.default_rng(0)
    d = a.astype(float) - b.astype(float)
    idx = rng.integers(0, len(d), size=(BOOT, len(d)))
    means = d[idx].mean(axis=1)
    return float(d.mean()), float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def classify(diff, lo, hi, disc):
    if disc < FLOOR:
        return "inconclusive"
    if diff >= MDE and lo > 0:
        return "supported"
    if lo >= -TIE and hi <= TIE:
        return "tie"
    if hi < 0:
        return "reversed"
    return "inconclusive"


def validate(run, test_tok, y_test, facts):
    """run: dict with cohort, preds, word_sets, record. Returns (checks, recomputed)."""
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    rec, ws, preds, cohort = run["record"], run["word_sets"], run["preds"], run["cohort"]
    n_test_gold = len(y_test)
    check("test rows with gold label", n_test_gold == 9824, f"{n_test_gold} of expected 9824")
    expected = np.sort(np.random.default_rng(COHORT_SEED).permutation(n_test_gold)[:COHORT_N])
    check("cohort indices follow the protocol rule", cohort.shape == expected.shape and np.array_equal(cohort, expected),
          f"{len(cohort)} indices, sorted rng(0) permutation prefix of {COHORT_N}")
    check("cohort indices unique and in range", len(set(cohort.tolist())) == len(cohort) and cohort.min() >= 0
          and cohort.max() < n_test_gold)
    y = y_test[cohort]
    check("n_test", rec["n_test"] == len(y) == COHORT_N, f"record {rec['n_test']}, recomputed {len(y)}")
    check("n_train", rec["n_train"] == facts["n_train"], f"record {rec['n_train']}, recomputed {facts['n_train']}")

    correct = {}
    for arm in ARMS:
        p = preds[arm]
        ok_shape = p.shape == (COHORT_N,) and set(np.unique(p).tolist()) <= {0, 1, 2}
        check(f"pred_{arm} shape and label range", ok_shape, f"shape {p.shape}")
        correct[arm] = (p == y) if ok_shape else np.zeros(len(y), bool)
        acc = float(correct[arm].mean())
        check(f"accuracy {arm}", acc == rec["accuracy"][arm],
              f"recomputed {int(correct[arm].sum())}/{len(y)} = {acc}, record {rec['accuracy'][arm]}")

    maj_acc = float((y == facts["majority"]).mean())
    check("majority label and accuracy", rec["majority"]["label"] == facts["majority"] and rec["majority"]["accuracy"] == maj_acc,
          f"label {facts['majority']}, {int((y == facts['majority']).sum())}/{len(y)} = {maj_acc}")

    # word sets
    pmi = ws["pmi"]
    check("PMI set recomputed from training split", set(pmi) == facts["pmi"] and len(pmi) == len(set(pmi)),
          f"{len(set(pmi) & facts['pmi'])} of {len(facts['pmi'])} recomputed words in record set of {len(pmi)}")
    check("n_pmi_words", rec["n_pmi_words"] == len(pmi),
          f"record {rec['n_pmi_words']}, list {len(pmi)}")
    check("full arm deletes nothing", ws["full"] == [])
    log_pmi = np.sort([math.log(facts["df"].get(w, 1)) for w in pmi])
    for s in (0, 1, 2):
        c = ws[f"control_s{s}"]
        ok = (len(c) == len(pmi) and len(set(c)) == len(c) and not (set(c) & set(pmi))
              and all(facts["df"].get(w, 0) >= 2 for w in c))
        gap = float(np.mean(np.abs(np.sort([math.log(facts["df"][w]) for w in c if w in facts["df"]]) - log_pmi))) if ok else None
        check(f"control_s{s} size, disjointness, df>=2", ok, f"{len(c)} words")
        check(f"control_s{s} frequency matched (mean abs sorted log-df gap < 0.25)", ok and gap < 0.25, f"gap {gap}")

    # tokens removed
    for arm in ARMS:
        frac = sum(facts["tok_count"].get(w, 0) for w in ws[arm]) / facts["n_tok"]
        check(f"train_tokens_removed {arm}", abs(frac - rec["train_tokens_removed"][arm]) < 1e-9,
              f"recomputed {frac}, record {rec['train_tokens_removed'][arm]}")

    # primary endpoint
    pr = rec["primary"]
    diff, lo, hi = bootstrap(correct["control_s0"], correct["pmi"])
    b = int((correct["control_s0"] & ~correct["pmi"]).sum())
    c = int((~correct["control_s0"] & correct["pmi"]).sum())
    p = float(binomtest(b, b + c, 0.5).pvalue) if b + c else 1.0
    check("primary diff", abs(diff - pr["diff"]) < 1e-12, f"recomputed {diff}, record {pr['diff']}")
    check("primary diff equals accuracy difference", abs(diff - (rec["accuracy"]["control_s0"] - rec["accuracy"]["pmi"])) < 1e-12)
    check("McNemar counts", (b, c, b + c) == (pr["mcnemar_control_only_correct"], pr["mcnemar_pmi_only_correct"], pr["discordant_pairs"]),
          f"recomputed {b}, {c}, {b + c}")
    check("McNemar exact p", math.isclose(p, pr["mcnemar_p"], rel_tol=1e-6), f"recomputed {p}, record {pr['mcnemar_p']}")
    check(f"primary 95% interval within {BOOT_TOL} (independent bootstrap)",
          abs(lo - pr["ci95"][0]) <= BOOT_TOL and abs(hi - pr["ci95"][1]) <= BOOT_TOL,
          f"recomputed [{lo}, {hi}], record {pr['ci95']}")
    outcome = classify(diff, lo, hi, b + c)
    check("outcome label", outcome == pr["outcome"] == classify(pr["diff"], *pr["ci95"], pr["discordant_pairs"]),
          f"recomputed {outcome}, record {pr['outcome']}")
    secondary = {}
    for s in (1, 2):
        d2, l2, h2 = bootstrap(correct[f"control_s{s}"], correct["pmi"])
        r2 = rec["secondary"][f"control_s{s}_minus_pmi"]
        secondary[f"control_s{s}_minus_pmi"] = {"diff": d2, "ci95": [l2, h2]}
        check(f"secondary control_s{s} minus pmi", abs(d2 - r2["diff"]) < 1e-12 and abs(l2 - r2["ci95"][0]) <= BOOT_TOL
              and abs(h2 - r2["ci95"][1]) <= BOOT_TOL, f"recomputed {d2} [{l2}, {h2}], record {r2}")

    # mechanism check
    pset = set(pmi)
    touched = np.array([bool(pset & set(test_tok[i])) for i in cohort])
    drop = correct["full"].astype(float) - correct["pmi"].astype(float)
    mc = rec["mechanism_check"]
    with_w = float(drop[touched].mean()) if touched.any() else None
    without_w = float(drop[~touched].mean()) if (~touched).any() else None
    check("mechanism check counts and drops",
          int(touched.sum()) == mc["test_with_pmi_word"] and int((~touched).sum()) == mc["test_without_pmi_word"]
          and with_w is not None and abs(with_w - mc["drop_full_to_pmi_with_word"]) < 1e-12
          and abs(without_w - mc["drop_full_to_pmi_without_word"]) < 1e-12,
          f"{int(touched.sum())} with, {int((~touched).sum())} without; drops {with_w}, {without_w}")
    recomputed = {"primary_endpoint": diff, "primary_ci95": [lo, hi], "mcnemar": [b, c, p], "outcome": outcome,
                  "accuracy": {a: float(correct[a].mean()) for a in ARMS}, "majority_accuracy": maj_acc,
                  "secondary": secondary,
                  "mechanism": {"with": int(touched.sum()), "without": int((~touched).sum()),
                                "drop_with": with_w, "drop_without": without_w}}
    return checks, recomputed


def load_run(run_dir):
    with open(os.path.join(run_dir, "extension.json")) as f:
        record = json.load(f)
    with open(os.path.join(run_dir, "word_sets.json")) as f:
        word_sets = json.load(f)
    return {"record": record, "word_sets": word_sets,
            "cohort": np.load(os.path.join(run_dir, "cohort_indices.npy"), allow_pickle=False),
            "preds": {a: np.load(os.path.join(run_dir, f"pred_{a}.npy"), allow_pickle=False) for a in ARMS}}


def corruptions(run, y_test):
    """Yield (name, corrupted run, corrupted test labels)."""
    r = copy.deepcopy(run)
    rng = np.random.default_rng(1)
    r["preds"]["pmi"] = r["preds"]["pmi"][rng.permutation(COHORT_N)]
    yield "reorder pred_pmi rows", r, y_test
    r = copy.deepcopy(run)
    r["record"]["accuracy"]["pmi"] += 1 / COHORT_N
    yield "change pmi accuracy by one row in extension.json", r, y_test
    r = copy.deepcopy(run)
    r["record"]["primary"]["diff"] += 0.001
    yield "change primary diff by 0.001", r, y_test
    r = copy.deepcopy(run)
    outside = sorted(set(range(len(y_test))) - set(r["cohort"].tolist()))[0]
    r["cohort"] = np.sort(np.concatenate([r["cohort"][1:], [outside]]))
    yield "swap one cohort member for an excluded row", r, y_test
    r = copy.deepcopy(run)
    r["word_sets"]["pmi"] = r["word_sets"]["pmi"][:-1] + ["person"]
    yield "replace one PMI word", r, y_test
    y2 = y_test.copy()
    i = int(run["cohort"][0])
    y2[i] = (y2[i] + 1) % 3
    yield "flip one gold test label", copy.deepcopy(run), y2
    r = copy.deepcopy(run)
    p = r["preds"]["control_s0"].copy()
    i = int(np.flatnonzero(p == y_test[run["cohort"]])[0])
    p[i] = (p[i] + 1) % 3
    r["preds"]["control_s0"] = p
    yield "flip one correct control_s0 prediction to a wrong label", r, y_test


def main(run_dir, out_path):
    run_dir = os.path.abspath(run_dir)
    inputs = {os.path.relpath(os.path.join(run_dir, f), PKG): sha(os.path.join(run_dir, f))
              for f in sorted(os.listdir(run_dir)) if f.endswith((".json", ".npy"))}
    data_checks = []
    for name, want in DATA_SHA.items():
        got = sha(os.path.join(DATA, name))
        inputs[f"cache/datasets/snli-hf-cdb5c3d/{name}"] = got
        data_checks.append({"name": f"sha256 {name} matches SOURCES.md", "ok": got == want, "detail": got})
    facts = train_facts()
    test_tok, y_test = load_split("test")
    run = load_run(run_dir)
    checks, recomputed = validate(run, test_tok, y_test, facts)
    checks = data_checks + checks
    tests = []
    for name, bad_run, bad_y in corruptions(run, y_test):
        bad_checks, _ = validate(bad_run, test_tok, bad_y, facts)
        failed = [c["name"] for c in bad_checks if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    out = {"validator": "validate/validate_extension.py", "run_dir": os.path.relpath(run_dir, PKG), "inputs": inputs,
           "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
           "checks": checks, "corruption_tests": tests, "recomputed": recomputed,
           "not_checked": ["exact control word draws (the protocol does not fix the random call sequence; "
                           "size, disjointness, df floor and frequency closeness are checked instead)",
                           "model training (out of scope per PROTOCOL.md Validation scope)",
                           "a prediction changed from one wrong label to another wrong label leaves every "
                           "accuracy-based metric unchanged, so no metric check can see it"]}
    with open(out_path, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"passed": out["passed"], "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": sum(t["rejected"] for t in tests), "of": len(tests)}, indent=1))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: validate_extension.py <run dir> <output json>")
    main(sys.argv[1], sys.argv[2])
