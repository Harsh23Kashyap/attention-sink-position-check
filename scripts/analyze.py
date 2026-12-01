"""Primary endpoint and secondary measures from per-book JSON files. Writes analysis.json; refuses to overwrite."""
import glob
import json
import os
import sys

import numpy as np

SEED = 20261201
N_BOOT = 10000
EQUIV_MARGIN = 0.03  # nats, on the mean of L_tok1 minus L_sink1


def load(out):
    rows = []
    for p in sorted(glob.glob(os.path.join(out, "book*.json"))):
        with open(p) as f:
            s = json.load(f)["policies"]
        rows.append({k: v["log_ppl"] for k, v in s.items()})
    return rows


def boot_ci(x, rng):
    x = np.asarray(x)
    means = rng.choice(x, size=(N_BOOT, len(x)), replace=True).mean(1)
    return [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))]


def analyze(rows):
    rng = np.random.default_rng(SEED)
    win = np.array([r["window_0+128"] for r in rows])
    s1 = np.array([r["sink_1+127"] for r in rows])
    s4 = np.array([r["sink_4+124"] for r in rows])
    sk = np.array([r["skip0_3+125"] for r in rows])
    t1 = np.array([r["tok1_1+127"] for r in rows])
    gap = win - s1
    R = (win - t1) / gap
    d = t1 - s1
    res = {
        "n_books": len(rows),
        "R_mean": float(R.mean()), "R_ci95": boot_ci(R, rng), "R_per_book": R.tolist(),
        "tok1_minus_sink1_mean": float(d.mean()), "tok1_minus_sink1_ci95": boot_ci(d, rng),
        "books_tok1_worse_than_sink1": int((d > 0).sum()),
        "skip0_3_minus_sink4_mean": float((sk - s4).mean()), "skip0_3_minus_sink4_ci95": boot_ci(sk - s4, rng),
        "window_minus_sink1_mean": float(gap.mean()), "books_window_worse_than_sink1": int((gap > 0).sum()),
        "sink4_minus_sink1_mean": float((s4 - s1).mean()),
    }
    lo, hi = res["R_ci95"]
    dlo, dhi = res["tok1_minus_sink1_ci95"]
    if res["books_window_worse_than_sink1"] < len(rows) * 0.8:
        res["outcome"] = "inconclusive: baseline ordering missing"
    elif hi < 0.5:
        res["outcome"] = "position-0 sink"
    elif R.mean() >= 0.8 or (-EQUIV_MARGIN < dlo and dhi < EQUIV_MARGIN):
        res["outcome"] = "any early token works"
    else:
        res["outcome"] = "inconclusive"
    return res


def main(out):
    path = os.path.join(out, "analysis.json")
    if os.path.exists(path):
        sys.exit(f"refusing to overwrite {path}")
    with open(path, "x") as f:
        json.dump(analyze(load(out)), f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
