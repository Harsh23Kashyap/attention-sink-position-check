"""Check an exported book card against the site's data.json and claims.json.

Usage: python3 website/tools/check_export.py <card.json>
Exit 0 only if the provenance matches and every value can be recomputed from data.json.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
PKG = os.path.dirname(SITE)


def load_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("FAIL no data.json in website/dist or website/public")


def main(path):
    card = json.load(open(path))
    data = load_data()
    claims = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json body does not match its data_sha256")
    for key, want in (("schema", 1), ("package_version", data["package_version"]), ("data_sha256", data["data_sha256"])):
        if card.get(key) != want:
            problems.append(f"{key} is {card.get(key)!r}, expected {want!r}")
    for cid in card.get("claim_ids", []):
        if cid not in claims:
            problems.append(f"claim {cid} not in claims.json")
    if not card.get("claim_ids"):
        problems.append("no claim ids")
    book = next((b for b in data["books"] if b["row"] == card.get("row")), None)
    if book is None:
        problems.append(f"row {card.get('row')!r} is not one of the measured books")
    else:
        a, b = card.get("compare", [None, None])
        if a not in data["policies"] or b not in data["policies"] or a == b:
            problems.append(f"compare {card.get('compare')!r} is not two different policies")
        else:
            diff = book["log_ppl"][a] - book["log_ppl"][b]
            if abs(card.get("difference_nats", 1e9) - diff) > 1e-12:
                problems.append("difference_nats does not match the two log perplexities")
        for k, v in book["log_ppl"].items():
            if abs(card.get("log_ppl", {}).get(k, 1e9) - v) > 1e-12:
                problems.append(f"log_ppl {k} differs from data.json")
        lp = book["log_ppl"]
        r = (lp["window"] - lp["tok1"]) / (lp["window"] - lp["sink1"])
        if abs(card.get("R", 1e9) - r) > 1e-9:
            problems.append("R does not recompute from the three log perplexities")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", os.path.basename(path))
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1]))
