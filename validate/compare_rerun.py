"""Compare the clean rerun in results/rerun-1 with the original outputs by PROTOCOL.md's tolerance rules.

Rule (PROTOCOL.md, Rerun tolerance): each book's log perplexity per policy within 1e-4 nats,
the primary endpoint within 0.005. The primary endpoint is compared on the rerun books only,
because the rerun covers a subset of the cohort. Writes results/rerun.json once; refuses to overwrite.

Run: environment/.venv/bin/python -B validate/compare_rerun.py
"""
import json
import os
import sys

import numpy as np

PKG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
WARM = 128
LP_TOL = 1e-4
R_TOL = 0.005
RERUN_DIR = "results/rerun-1"
ORIG_DIR = "results/protocol-a1"
P = PKG
CMD = ("cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env -i "
       "PATH=/usr/bin:/bin HOME={p}/environment/.home HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false "
       "PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 {p}/environment/.venv/bin/python -B {p}/scripts/a1_eval_book.py "
       "--book {b} --out {p}/results/rerun-1")


def lp(a):
    return float(np.mean(a[WARM:]))


def r_of(L):
    return (L["window_0+128"] - L["tok1_1+127"]) / (L["window_0+128"] - L["sink_1+127"])


def main():
    out = os.path.join(PKG, "results/rerun.json")
    if os.path.exists(out):
        sys.exit("refusing to overwrite results/rerun.json")
    books = sorted(int(f[4:7]) for f in os.listdir(os.path.join(PKG, RERUN_DIR)) if f.endswith(".npz"))
    compared, diffs, rows = [], [], {}
    for b in books:
        new = np.load(os.path.join(PKG, RERUN_DIR, f"book{b:03d}.npz"))
        old = np.load(os.path.join(PKG, ORIG_DIR, f"book{b:03d}.npz"))
        if not np.array_equal(new["ids"], old["ids"]):
            diffs.append({"field": f"book{b:03d}.ids", "detail": "token ids differ"})
        Ln, Lo = {}, {}
        for p in [k for k in old.files if k != "ids"]:
            Ln[p], Lo[p] = lp(new[p]), lp(old[p])
            compared.append(f"book{b:03d}.policies.{p}.log_ppl")
            d = abs(Ln[p] - Lo[p])
            if d > LP_TOL:
                diffs.append({"field": f"book{b:03d}.{p}.log_ppl", "original": Lo[p], "rerun": Ln[p], "abs_diff": d})
            rows[f"book{b:03d}.{p}"] = {"original": Lo[p], "rerun": Ln[p], "abs_diff": d,
                                        "max_token_abs_diff": float(np.max(np.abs(new[p] - old[p])))}
        rows[f"book{b:03d}.R"] = {"original": r_of(Lo), "rerun": r_of(Ln), "abs_diff": abs(r_of(Ln) - r_of(Lo))}
        compared.append(f"book{b:03d}.R")
        if abs(r_of(Ln) - r_of(Lo)) > R_TOL:
            diffs.append({"field": f"book{b:03d}.R", "original": r_of(Lo), "rerun": r_of(Ln)})
    rec = {"label": "clean rerun",
           "environment": "same locked environment (environment/.venv from uv.lock, no new build); python -B, "
                          "PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, env -i with HF_HUB_OFFLINE=1 and TRANSFORMERS_OFFLINE=1; "
                          "model weights and PG19 read from the existing offline caches",
           "scope": f"rows {books} under window_0+128, sink_1+127 and tok1_1+127, into {RERUN_DIR}; "
                    "a subset of the 8-book amended cohort, see unrun",
           "commands": [CMD.format(p=P, b=b) for b in books],
           "compared": compared, "excluded_fields": ["seconds", "receipt timings"],
           "tolerances": {"log_ppl_nats": LP_TOL, "R": R_TOL, "source": "PROTOCOL.md, Rerun tolerance"},
           "matched": bool(books) and not diffs, "differences": diffs, "values": rows,
           "unrun": [CMD.format(p=P, b=b) for b in (8, 9) if b not in books]
           + ["rows 2 to 5 under all 6 sealed policies (dense, window_0+128, sink_1+127, sink_4+124, skip0_3+125, tok1_1+127): "
              "cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env -i "
              f"PATH=/usr/bin:/bin HOME={P}/environment/.home HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 "
              f"{P}/environment/.venv/bin/python -B {P}/scripts/eval_book.py --book <2..5> --out {P}/results/rerun-2",
              "mechanism check rerun (scripts/mechanism.py on rows 2 to 9)"]}
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(f"matched={rec['matched']} books={books} differences={len(diffs)}")


if __name__ == "__main__":
    main()
