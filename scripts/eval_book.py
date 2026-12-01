"""Evaluate one PG19 test book under every cache policy and write per-token NLL. Refuses to overwrite."""
import argparse
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import sinkeval  # noqa: E402

N_TOKENS = 2048
WARM = 128  # predictions before the first eviction are identical across policies and are excluded


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--book", type=int, required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    npz_path = os.path.join(args.out, f"book{args.book:03d}.npz")
    json_path = os.path.join(args.out, f"book{args.book:03d}.json")
    for p in (npz_path, json_path):
        if os.path.exists(p):
            sys.exit(f"refusing to overwrite {p}")
    os.makedirs(args.out, exist_ok=True)
    tok, model = sinkeval.load_model()
    ids = sinkeval.book_tokens(tok, args.book, N_TOKENS)
    nll, summary = {}, {"book": args.book, "n_tokens": N_TOKENS, "scored_from_index": WARM, "policies": {}}
    for name, policy in sinkeval.POLICIES.items():
        t0 = time.time()
        nll[name] = sinkeval.token_nll(model, ids, policy)
        summary["policies"][name] = {
            "log_ppl": sinkeval.log_ppl(nll[name], WARM), "ppl": sinkeval.ppl(nll[name], WARM),
            "n_scored": int(len(nll[name]) - WARM), "seconds": round(time.time() - t0, 2)}
        print(name, summary["policies"][name], flush=True)
    with open(npz_path, "xb") as f:
        np.savez_compressed(f, ids=ids.numpy(), **nll)
    with open(json_path, "x") as f:
        json.dump(summary, f, indent=1)


if __name__ == "__main__":
    main()
