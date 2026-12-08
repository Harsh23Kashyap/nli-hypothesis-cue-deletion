"""Development-slice baseline: hypothesis-only classifier and majority class on SNLI validation."""
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import hyponly  # noqa: E402


def main(out_dir):
    if os.path.exists(out_dir):
        sys.exit(f"refusing to overwrite {out_dir}")
    os.makedirs(out_dir)
    t0 = time.time()
    train_text, y_train = hyponly.load_split("train")
    dev_text, y_dev = hyponly.load_split("validation")
    train_tok = [hyponly.tokenize(t) for t in train_text]
    dev_tok = [hyponly.tokenize(t) for t in dev_text]
    maj_acc, maj_label = hyponly.majority_accuracy(y_train, y_dev)
    pred_bi = hyponly.fit_predict(train_tok, y_train, dev_tok, seed=0, ngram=(1, 2))
    t_bi = time.time() - t0
    # A unigram model's disagreement with the bigram model feeds the power calculation in PROTOCOL.md.
    pred_uni = hyponly.fit_predict(train_tok, y_train, dev_tok, seed=1, ngram=(1, 1))
    c_bi, c_uni = pred_bi == y_dev, pred_uni == y_dev
    discordant = float(np.mean(c_bi != c_uni))
    record = {
        "split": "validation", "n_train": len(y_train), "n_eval": len(y_dev),
        "majority_label": maj_label, "majority_accuracy": maj_acc,
        "hyp_only_unigram_bigram_accuracy": float(c_bi.mean()),
        "hyp_only_unigram_accuracy_seed1": float(c_uni.mean()),
        "discordant_fraction_bigram_vs_unigram": discordant,
        "seconds_first_model_including_load": round(t_bi, 1),
        "seconds_total": round(time.time() - t0, 1),
    }
    with open(os.path.join(out_dir, "baseline-dev.json"), "x") as f:
        json.dump(record, f, indent=1)
    np.save(os.path.join(out_dir, "pred_unigram_bigram.npy"), pred_bi, allow_pickle=False)
    print(json.dumps(record, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "baseline-dev"))
