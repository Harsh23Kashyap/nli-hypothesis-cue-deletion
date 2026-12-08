"""Hypothesis-only SNLI classifier, PMI word ranking and word masking."""
import math
import os
import random
import re
from collections import Counter

import numpy as np

DATA_DIR = os.environ.get(
    "SNLI_DIR", "../../cache/datasets/snli-hf-cdb5c3d")
LABELS = (0, 1, 2)  # Hugging Face order: entailment, neutral, contradiction
TOKEN = re.compile(r"\w+|[^\w\s]")


def tokenize(text):
    return TOKEN.findall(text.lower())


def load_split(name, data_dir=DATA_DIR):
    import pandas as pd
    df = pd.read_parquet(os.path.join(data_dir, f"{name}-00000-of-00001.parquet"))
    df = df[df.label.isin(LABELS)].reset_index(drop=True)
    return list(df.hypothesis), np.asarray(df.label, dtype=int)


def majority_accuracy(train_labels, eval_labels):
    top = Counter(train_labels.tolist()).most_common(1)[0][0]
    return float(np.mean(eval_labels == top)), int(top)


def pmi_table(token_lists, labels, smoothing=100.0):
    """PMI(word, class) from per-hypothesis word presence, add-`smoothing` on every cell."""
    counts = {y: Counter() for y in LABELS}
    for toks, y in zip(token_lists, labels):
        counts[int(y)].update(set(toks))
    vocab = sorted(set().union(*counts.values()))
    total = sum(sum(c.values()) for c in counts.values()) + smoothing * len(vocab) * len(LABELS)
    p_class = {y: (sum(counts[y].values()) + smoothing * len(vocab)) / total for y in LABELS}
    table = {}
    for w in vocab:
        joint = {y: (counts[y][w] + smoothing) / total for y in LABELS}
        p_word = sum(joint.values())
        table[w] = {y: math.log(joint[y] / (p_word * p_class[y])) for y in LABELS}
    return table


def top_pmi_words(table, k):
    """Top k words per class, ties broken alphabetically; returns the union."""
    chosen = set()
    for y in LABELS:
        ranked = sorted(table, key=lambda w: (-table[w][y], w))
        chosen.update(ranked[:k])
    return sorted(chosen)


def document_frequency(token_lists):
    df = Counter()
    for toks in token_lists:
        df.update(set(toks))
    return df


def frequency_matched_words(targets, doc_freq, seed, exclude=()):
    """For each target word, draw an unused word whose training document frequency is closest in log scale."""
    rng = random.Random(seed)
    banned = set(targets) | set(exclude)
    pool = sorted(w for w in doc_freq if w not in banned and doc_freq[w] >= 2)
    logs = np.log(np.array([doc_freq[w] for w in pool], dtype=float))
    used = set()
    out = []
    for t in sorted(targets):
        dist = np.abs(logs - math.log(max(doc_freq.get(t, 1), 1)))
        order = np.argsort(dist, kind="stable")
        window = [pool[i] for i in order[:50] if pool[i] not in used][:10]
        pick = rng.choice(window)
        used.add(pick)
        out.append(pick)
    return sorted(out)


def mask(token_lists, words):
    drop = set(words)
    return [[t for t in toks if t not in drop] for toks in token_lists]


def fit_predict(train_tokens, train_labels, eval_tokens, seed=0, ngram=(1, 2)):
    from sklearn.feature_extraction.text import CountVectorizer
    from sklearn.linear_model import SGDClassifier
    vec = CountVectorizer(analyzer=lambda toks: _ngrams(toks, ngram), binary=True)
    x_train = vec.fit_transform(train_tokens)
    clf = SGDClassifier(loss="log_loss", alpha=1e-6, max_iter=20, tol=1e-4, random_state=seed)
    clf.fit(x_train, train_labels)
    return clf.predict(vec.transform(eval_tokens)).astype(int)


def _ngrams(toks, ngram):
    lo, hi = ngram
    out = []
    for n in range(lo, hi + 1):
        out.extend(" ".join(toks[i:i + n]) for i in range(len(toks) - n + 1))
    return out


def paired_bootstrap(correct_a, correct_b, reps=2000, seed=0):
    """95% interval for mean(correct_a) minus mean(correct_b), resampling examples."""
    rng = np.random.default_rng(seed)
    diff = correct_a.astype(float) - correct_b.astype(float)
    n = len(diff)
    stats = np.array([diff[rng.integers(0, n, n)].mean() for _ in range(reps)])
    return float(diff.mean()), float(np.quantile(stats, 0.025)), float(np.quantile(stats, 0.975))


def mcnemar_exact(correct_a, correct_b):
    from scipy.stats import binomtest
    b = int(np.sum(correct_a & ~correct_b))
    c = int(np.sum(~correct_a & correct_b))
    p = binomtest(b, b + c, 0.5).pvalue if b + c else 1.0
    return b, c, float(p)
