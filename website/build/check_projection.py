"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
RUN = os.path.join(PKG, "results", "extension", "run-1")


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if [c["id"] for c in data["claims"]] != list(claims):
        problems.append("claim ids differ from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    ext = json.load(open(os.path.join(RUN, "extension.json")))
    words = json.load(open(os.path.join(RUN, "word_sets.json")))
    if data["accuracy"] != ext["accuracy"]:
        problems.append("accuracy differs from extension.json")
    if data["majority_accuracy"] != ext["majority"]["accuracy"] or data["n_test"] != ext["n_test"]:
        problems.append("majority or n_test differs from extension.json")
    if data["primary"] != {k: ext["primary"][k] for k in ("diff", "ci95", "outcome")}:
        problems.append("primary differs from extension.json")
    if sorted(data["pmi_words"]) != sorted(words["pmi"]) or data["control_words"] != words["control_s0"]:
        problems.append("word sets differ from word_sets.json")
    shown = {"C1": [2, 5], "C4": [0], "C5": [0, 1]}
    arms = {("C1", 2): "pmi", ("C1", 5): "control_s0", ("C4", 0): "full", ("C5", 0): "control_s1", ("C5", 1): "control_s2"}
    for cid, idx in shown.items():
        for i in idx:
            want = f"{100 * ext['accuracy'][arms[(cid, i)]]:.2f}%"
            if claims[cid]["display_values"][i] != want:
                problems.append(f"{cid} display value {i} is not {want}")
    hero = data["cases"][0]
    if not (hero["kind"] == "cue lost" and hero["predictions"]["pmi"] != hero["gold"] == hero["predictions"]["control_s0"]):
        problems.append("first case does not match the first-screen caption")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the file body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
