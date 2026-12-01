"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import POLICIES, books_from_results  # noqa: E402

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if data["policies"] != POLICIES:
        problems.append("policy map differs")
    if data["books"] != books_from_results():
        problems.append("books differ from results")
    for b in data["books"]:
        shown = list(b["show"]["log_ppl"].values()) + [b["show"][k] for k in ("R", "tok1_minus_sink1", "window_minus_sink1", "window_minus_tok1")]
        for s in shown:
            if s not in claims["C18"]["display_values"]:
                problems.append(f"row {b['row']} value {s} not in C18")
        for s in (b["show"]["attn_token0"], b["show"]["attn_tokens1_3"]):
            if s not in claims["C19"]["display_values"]:
                problems.append(f"row {b['row']} value {s} not in C19")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
