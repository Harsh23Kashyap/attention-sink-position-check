"""Mechanism check: attention share on token 0 and on tokens 1 to 3 under the dense cache. Refuses to overwrite."""
import argparse
import json
import os
import sys

import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import sinkeval  # noqa: E402

N_TOKENS = 2048
QUERY_FROM = 1024
LAYERS_FROM = 2


@torch.no_grad()
def shares(model, ids):
    out = model(input_ids=ids.view(1, -1), output_attentions=True)
    per_layer = []
    for layer, att in enumerate(out.attentions):
        q = att[0, :, QUERY_FROM:, :]  # heads x queries x keys
        per_layer.append({"layer": layer, "token0": q[..., 0].mean().item(), "tokens1_3": q[..., 1:4].sum(-1).mean().item()})
    used = [r for r in per_layer if r["layer"] >= LAYERS_FROM]
    return {"per_layer": per_layer,
            "token0_mean": sum(r["token0"] for r in used) / len(used),
            "tokens1_3_mean": sum(r["tokens1_3"] for r in used) / len(used)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--books", type=int, nargs="+", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    path = os.path.join(args.out, "mechanism.json")
    if os.path.exists(path):
        sys.exit(f"refusing to overwrite {path}")
    tok, model = sinkeval.load_model()
    model.config._attn_implementation = "eager"
    res = {f"book{b:03d}": shares(model, sinkeval.book_tokens(tok, b, N_TOKENS)) for b in args.books}
    os.makedirs(args.out, exist_ok=True)
    with open(path, "x") as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    main()
