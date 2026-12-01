"""AMENDMENT-1 analysis: primary endpoint on rows 2 to 9 using the sealed bootstrap settings. Refuses to overwrite."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import EQUIV_MARGIN, SEED, boot_ci  # noqa: E402

SEALED_ROWS = range(2, 6)  # written by the sealed runner before it stopped
A1_ROWS = range(6, 10)


def log_ppls(path):
    with open(path) as f:
        return {k: v["log_ppl"] for k, v in json.load(f)["policies"].items()}


def main(pkg):
    out = os.path.join(pkg, "results/protocol-a1")
    path = os.path.join(out, "analysis.json")
    if os.path.exists(path):
        sys.exit(f"refusing to overwrite {path}")
    rows = [log_ppls(os.path.join(pkg, f"results/protocol/book{b:03d}.json")) for b in SEALED_ROWS]
    rows += [log_ppls(os.path.join(out, f"book{b:03d}.json")) for b in A1_ROWS]
    books = list(SEALED_ROWS) + list(A1_ROWS)
    n = len(rows)
    rng = np.random.default_rng(SEED)
    win = np.array([r["window_0+128"] for r in rows])
    s1 = np.array([r["sink_1+127"] for r in rows])
    t1 = np.array([r["tok1_1+127"] for r in rows])
    gap = win - s1
    R = (win - t1) / gap
    d = t1 - s1
    res = {"books": books, "n_books": n,
           "R_mean": float(R.mean()), "R_ci95": boot_ci(R, rng), "R_per_book": R.tolist(),
           "tok1_minus_sink1_mean": float(d.mean()), "tok1_minus_sink1_ci95": boot_ci(d, rng),
           "tok1_minus_sink1_per_book": d.tolist(),
           "books_tok1_worse_than_sink1": int((d > 0).sum()),
           "window_minus_sink1_mean": float(gap.mean()), "books_window_worse_than_sink1": int((gap > 0).sum())}
    sec = rows[:len(SEALED_ROWS)]
    res["secondary_sealed_rows_only"] = {
        "books": list(SEALED_ROWS),
        "skip0_3_minus_sink4": [r["skip0_3+125"] - r["sink_4+124"] for r in sec],
        "sink4_minus_sink1": [r["sink_4+124"] - r["sink_1+127"] for r in sec]}
    lo, hi = res["R_ci95"]
    dlo, dhi = res["tok1_minus_sink1_ci95"]
    floor = int(np.ceil(0.75 * n))  # 12 of 16 in the protocol, scaled
    same_dir = max(res["books_tok1_worse_than_sink1"], n - res["books_tok1_worse_than_sink1"])
    res["discordant_floor"] = {"required_same_direction": floor, "observed_same_direction": same_dir}
    if res["books_window_worse_than_sink1"] < n * 0.8:
        res["outcome"] = "inconclusive: baseline ordering missing"
    elif hi < 0.5 and res["books_tok1_worse_than_sink1"] >= floor:
        res["outcome"] = "position-0 sink"
    elif R.mean() >= 0.8 or (-EQUIV_MARGIN < dlo and dhi < EQUIV_MARGIN):
        res["outcome"] = "any early token works"
    else:
        res["outcome"] = "inconclusive"
    with open(path, "x") as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
