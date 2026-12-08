"""Check an exported case sheet against the site's data.json: provenance, claim ids, the case itself and its word lists.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARMS = {"full", "pmi", "control_s0", "control_s1", "control_s2"}


def main():
    export = json.load(open(sys.argv[1]))
    data_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "dist", "data.json")
    data = json.load(open(data_path))
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if export.get("schema") != 1 or export.get("kind") != "snli-case-sheet":
        problems.append("not a case sheet")
    if export.get("data_sha256") != data["data_sha256"] or export.get("package_version") != data["package_version"]:
        problems.append("provenance does not match data.json")
    ids = {c["id"] for c in data["claims"]}
    if not export.get("claim_ids") or not set(export["claim_ids"]) <= ids:
        problems.append("claim ids missing or unknown")
    case = export.get("case", {})
    match = [c for c in data["cases"] if c["cohort_position"] == case.get("cohort_position")]
    if not match or match[0] != case:
        problems.append("case does not match any saved case exactly")
    if export.get("compare_arm") not in ARMS - {"pmi"}:
        problems.append("compare arm is not a control or the no-deletion arm")
    tokens = case.get("tokens", [])
    if export.get("pmi_words_in_hypothesis") != [t for t in tokens if t in data["pmi_words"]]:
        problems.append("PMI word list does not follow from the case tokens")
    if export.get("control_words_in_hypothesis") != [t for t in tokens if t in data["control_words"]]:
        problems.append("control word list does not follow from the case tokens")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
