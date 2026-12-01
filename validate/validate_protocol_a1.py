"""Independent validator for the AMENDMENT-1 cohort (rows 2 to 9).

Reads only raw outputs (book*.npz, book*.json, receipts, analysis.json, mechanism.json),
PROTOCOL.md, AMENDMENT-1.md and results/freeze.json. Imports nothing from src/ or scripts/.
Recomputes log perplexity per policy, R per book, mean R, paired differences, counts,
the outcome rule, bootstrap intervals and the mechanism summary, then plants corruptions
and checks that each one is rejected.

Run: environment/.venv/bin/python -B validate/validate_protocol_a1.py
"""
import copy
import gzip
import hashlib
import json
import math
import os
import re
import sys

import numpy as np

PKG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
WARM = 128
N_TOKENS = 2048
SEALED_ROWS = [2, 3, 4, 5]
A1_ROWS = [6, 7, 8, 9]
COHORT = SEALED_ROWS + A1_ROWS
DEV_ROWS = [0, 1]
ALL_POLICIES = ["dense", "window_0+128", "sink_1+127", "sink_4+124", "skip0_3+125", "tok1_1+127"]
A1_POLICIES = ["window_0+128", "sink_1+127", "tok1_1+127"]
MARGIN = 0.03
SEED = 20261201
N_BOOT = 10000
EXACT = 1e-9
BOOT_TOL = 0.01  # resampling code differs from the producer's; intervals compared loosely


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def book_dir(b):
    return "results/protocol" if b in SEALED_ROWS else "results/protocol-a1"


def load():
    data = {"books": {}, "inputs": {}}
    for b in COHORT:
        base = os.path.join(book_dir(b), f"book{b:03d}")
        z = np.load(os.path.join(PKG, base + ".npz"))
        with open(os.path.join(PKG, base + ".json")) as f:
            js = json.load(f)
        with gzip.open(os.path.join(PKG, book_dir(b), "receipts", f"book{b:03d}.json.gz"), "rt") as f:
            receipt = json.load(f)
        data["books"][b] = {"arrays": {k: np.array(z[k]) for k in z.files}, "json": js, "receipt_stdout": receipt["stdout"],
                            "receipt_rc": receipt["returncode"]}
        for rel in (base + ".npz", base + ".json"):
            data["inputs"][rel] = sha256(os.path.join(PKG, rel))
    for b in DEV_ROWS:
        z = np.load(os.path.join(PKG, f"results/baseline/book{b:03d}.npz"))
        data.setdefault("dev_ids", {})[b] = np.array(z["ids"])
    for rel in ("results/protocol-a1/analysis.json", "results/protocol-a1/mechanism.json", "results/freeze.json"):
        with open(os.path.join(PKG, rel)) as f:
            data[os.path.basename(rel).split(".")[0]] = json.load(f)
        data["inputs"][rel] = sha256(os.path.join(PKG, rel))
    data["seal_now"] = {rel: sha256(os.path.join(PKG, rel)) for rel in data["freeze"]["files"]}
    with open(os.path.join(PKG, "PROTOCOL.md")) as f:
        data["protocol_text"] = f.read()
    return data


def bootstrap_ci(x, seed=SEED, n=N_BOOT):
    x = np.asarray(x, dtype=float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), size=(n, len(x)))
    means = x[idx].mean(axis=1)
    return [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))]


def lp(nll):
    return float(np.mean(nll[WARM:]))


def run_checks(d):
    checks = []

    def ok(name, cond, detail=""):
        checks.append({"name": name, "ok": bool(cond), "detail": detail})

    # seal
    changed = [k for k, v in d["freeze"]["files"].items() if d["seal_now"].get(k) != v]
    ok("sealed files match results/freeze.json", not changed, f"{len(d['freeze']['files'])} files; changed: {changed}")
    ok("protocol states cohort rows 2 to 17 and dev rows 0 and 1", "rows 2 to 17" in d["protocol_text"] and "Rows 0 and 1" in d["protocol_text"])

    # membership and splits
    books = sorted(d["books"])
    ok("cohort is rows 2 to 9 (first 8 of the sealed rule)", books == COHORT, f"books {books}")
    ok("json book field matches file row", all(d["books"][b]["json"]["book"] == b for b in books))
    ids = {b: d["books"][b]["arrays"]["ids"] for b in books}
    ok("ids length 2048 per book", all(len(v) == N_TOKENS for v in ids.values()))
    pairs = [(a, c) for i, a in enumerate(books) for c in books[i + 1:] if np.array_equal(ids[a], ids[c])]
    ok("no two cohort books share token ids", not pairs, f"identical pairs {pairs}")
    leak = [(a, c) for a in books for c, dv in d.get("dev_ids", {}).items() if np.array_equal(ids[a], dv)]
    ok("no cohort book equals a development book", not leak, f"{leak}")

    # per-policy arrays and recomputed log ppl
    bad_shape, bad_lp, bad_ppl, bad_n, missing, bad_receipt = [], [], [], [], [], []
    for b in books:
        bk = d["books"][b]
        want = ALL_POLICIES if b in SEALED_ROWS else A1_POLICIES
        have = sorted(k for k in bk["arrays"] if k != "ids")
        if have != sorted(want) or sorted(bk["json"]["policies"]) != sorted(want):
            missing.append(b)
            continue
        for p in want:
            a = bk["arrays"][p]
            if a.shape != (N_TOKENS - 1,) or not np.all(np.isfinite(a)) or np.any(a < 0):
                bad_shape.append((b, p))
                continue
            js = bk["json"]["policies"][p]
            if abs(lp(a) - js["log_ppl"]) > EXACT:
                bad_lp.append((b, p))
            if abs(math.exp(js["log_ppl"]) - js["ppl"]) > 1e-6 * js["ppl"]:
                bad_ppl.append((b, p))
            if js["n_scored"] != N_TOKENS - 1 - WARM:
                bad_n.append((b, p))
            m = re.search(re.escape(p) + r" \{'log_ppl': ([0-9.eE+-]+)", bk["receipt_stdout"])
            if not m or abs(float(m.group(1)) - lp(a)) > EXACT:
                bad_receipt.append((b, p))
        if bk["receipt_rc"] != 0:
            bad_receipt.append((b, "returncode"))
    ok("policy set per book (6 on rows 2 to 5, 3 on rows 6 to 9)", not missing, f"bad books {missing}")
    ok("NLL arrays length 2047, finite, non-negative", not bad_shape, f"{bad_shape}")
    ok("log_ppl = mean NLL over predictions 129 to 2047 (exact)", not bad_lp, f"{bad_lp}")
    ok("ppl = exp(log_ppl)", not bad_ppl, f"{bad_ppl}")
    ok("n_scored = 1919", not bad_n, f"{bad_n}")
    ok("receipt stdout log_ppl matches recomputed value, return code 0", not bad_receipt, f"{bad_receipt}")
    if missing or bad_shape:
        return checks, {}

    L = {b: {p: lp(d["books"][b]["arrays"][p]) for p in (ALL_POLICIES if b in SEALED_ROWS else A1_POLICIES)} for b in books}
    R = [(L[b]["window_0+128"] - L[b]["tok1_1+127"]) / (L[b]["window_0+128"] - L[b]["sink_1+127"]) for b in books]
    diff = [L[b]["tok1_1+127"] - L[b]["sink_1+127"] for b in books]
    wgap = [L[b]["window_0+128"] - L[b]["sink_1+127"] for b in books]
    r_ci, d_ci = bootstrap_ci(R), bootstrap_ci(diff)
    n_window_worse = sum(g > 0 for g in wgap)
    n_tok1_worse = sum(x > 0 for x in diff)
    same_dir = max(n_tok1_worse, sum(x < 0 for x in diff))
    floor = math.ceil(12 / 16 * len(books))
    ordering_floor = math.ceil(0.8 * len(books))
    if n_window_worse < ordering_floor:
        outcome = "inconclusive"
    elif r_ci[1] < 0.5 and same_dir >= floor:
        outcome = "position-0 sink"
    elif float(np.mean(R)) >= 0.8 or (d_ci[0] > -MARGIN and d_ci[1] < MARGIN):
        outcome = "any early token works"
    else:
        outcome = "inconclusive"

    an = d["analysis"]
    ok("analysis books and n_books", an["books"] == books and an["n_books"] == len(books))
    ok("R per book recomputed (exact, order kept)", len(an["R_per_book"]) == len(R) and all(abs(a - c) < EXACT for a, c in zip(an["R_per_book"], R)))
    ok("mean R recomputed (exact)", abs(an["R_mean"] - float(np.mean(R))) < EXACT, f"{float(np.mean(R)):.6f}")
    ok("R 95% bootstrap interval (within 0.01)", all(abs(a - c) < BOOT_TOL for a, c in zip(an["R_ci95"], r_ci)), f"recomputed {r_ci}")
    ok("tok1 minus sink1 per book and mean (exact)", all(abs(a - c) < EXACT for a, c in zip(an["tok1_minus_sink1_per_book"], diff))
       and abs(an["tok1_minus_sink1_mean"] - float(np.mean(diff))) < EXACT)
    ok("tok1 minus sink1 interval (within 0.01)", all(abs(a - c) < BOOT_TOL for a, c in zip(an["tok1_minus_sink1_ci95"], d_ci)), f"recomputed {d_ci}")
    ok("window minus sink1 mean (exact)", abs(an["window_minus_sink1_mean"] - float(np.mean(wgap))) < EXACT)
    ok("count books_tok1_worse_than_sink1", an["books_tok1_worse_than_sink1"] == n_tok1_worse, f"{n_tok1_worse} of {len(books)}")
    ok("count books_window_worse_than_sink1", an["books_window_worse_than_sink1"] == n_window_worse, f"{n_window_worse} of {len(books)}")
    ok("discordant floor 6 of 8 and observed count", an["discordant_floor"] == {"required_same_direction": floor, "observed_same_direction": same_dir})
    ok("outcome label recomputed from the rules", an["outcome"] == outcome, f"recomputed '{outcome}'")
    sec = an["secondary_sealed_rows_only"]
    s1 = [L[b]["skip0_3+125"] - L[b]["sink_4+124"] for b in SEALED_ROWS]
    s2 = [L[b]["sink_4+124"] - L[b]["sink_1+127"] for b in SEALED_ROWS]
    ok("secondary differences rows 2 to 5 (exact)", sec["books"] == SEALED_ROWS
       and all(abs(a - c) < EXACT for a, c in zip(sec["skip0_3_minus_sink4"], s1))
       and all(abs(a - c) < EXACT for a, c in zip(sec["sink4_minus_sink1"], s2)))

    mech = d["mechanism"]
    mkeys = sorted(mech)
    ok("mechanism covers rows 2 to 9", mkeys == [f"book{b:03d}" for b in books], f"{mkeys}")
    bad_m, t0_larger = [], 0
    for k in mkeys:
        layers = [r for r in mech[k]["per_layer"] if 2 <= r["layer"] <= 11]
        t0 = float(np.mean([r["token0"] for r in layers]))
        t13 = float(np.mean([r["tokens1_3"] for r in layers]))
        if len(layers) != 10 or abs(t0 - mech[k]["token0_mean"]) > 1e-9 or abs(t13 - mech[k]["tokens1_3_mean"]) > 1e-9:
            bad_m.append(k)
        t0_larger += t0 > t13
    ok("mechanism means = average of layers 2 to 11", not bad_m, f"{bad_m}")

    recomputed = {"primary_endpoint": float(np.mean(R)), "R_ci95": r_ci, "R_per_book": R,
                  "tok1_minus_sink1_mean": float(np.mean(diff)), "tok1_minus_sink1_ci95": d_ci,
                  "window_minus_sink1_mean": float(np.mean(wgap)), "books_tok1_worse": n_tok1_worse,
                  "books_window_worse": n_window_worse, "n_books": len(books), "outcome": outcome,
                  "mechanism_books_token0_larger": t0_larger, "mechanism_books": len(mkeys),
                  "log_ppl": {str(b): L[b] for b in books}}
    return checks, recomputed


def corruptions(d):
    def reorder(x):
        x["analysis"]["R_per_book"] = list(reversed(x["analysis"]["R_per_book"]))

    def swap_books(x):
        a, c = x["books"][6]["arrays"], x["books"][7]["arrays"]
        a["sink_1+127"], c["sink_1+127"] = c["sink_1+127"].copy(), a["sink_1+127"].copy()

    def score_change(x):
        x["books"][3]["arrays"]["tok1_1+127"][500] += 0.5

    def json_score_change(x):
        x["analysis"]["R_mean"] += 0.01

    def drop_book(x):
        del x["books"][9]

    def add_dev_book(x):
        x["books"][8]["arrays"]["ids"] = x["dev_ids"][0].copy()

    def flip_labels(x):
        a = x["books"][5]["arrays"]
        a["sink_1+127"], a["tok1_1+127"] = a["tok1_1+127"].copy(), a["sink_1+127"].copy()

    def flip_outcome(x):
        x["analysis"]["outcome"] = "position-0 sink"

    def flip_count(x):
        x["analysis"]["books_tok1_worse_than_sink1"] = 8

    def seal_edit(x):
        x["seal_now"]["scripts/analyze.py"] = "0" * 64

    tests = [("reorder per-book R list", reorder), ("swap one policy's NLL between two books", swap_books),
             ("change one token NLL by 0.5 nats", score_change), ("change reported mean R by 0.01", json_score_change),
             ("membership: drop row 9", drop_book), ("membership: replace row 8 with development row 0", add_dev_book),
             ("label flip: swap sink_1+127 and tok1_1+127 on row 5", flip_labels),
             ("label flip: outcome to position-0 sink", flip_outcome), ("count change: tok1 worse on 8", flip_count),
             ("sealed file hash changed", seal_edit)]
    out = []
    for name, fn in tests:
        x = copy.deepcopy(d)
        fn(x)
        checks, _ = run_checks(x)
        failed = [c["name"] for c in checks if not c["ok"]]
        out.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    return out


def main():
    d = load()
    checks, recomputed = run_checks(d)
    tests = corruptions(d)
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in tests)
    rec = {"validator": "validate/validate_protocol_a1.py", "label": "separately implemented local validation",
           "scope": "AMENDMENT-1 cohort, rows 2 to 9; recomputed from saved per-token NLL arrays, the model is not rerun",
           "inputs": d["inputs"], "passed": passed, "checks": checks, "corruption_tests": tests, "recomputed": recomputed}
    out = os.path.join(PKG, "results/protocol-a1-validation.json")
    with open(out, "w") as f:
        json.dump(rec, f, indent=1)
    print(f"passed={passed} checks {sum(c['ok'] for c in checks)}/{len(checks)} corruptions rejected "
          f"{sum(t['rejected'] for t in tests)}/{len(tests)}")
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"])
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
