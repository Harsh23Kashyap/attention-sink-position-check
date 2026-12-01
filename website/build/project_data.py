"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
POLICIES = {"window": "window_0+128", "sink1": "sink_1+127", "tok1": "tok1_1+127"}
SITE_CLAIMS = ["C2", "C4", "C6", "C7", "C18", "C19"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def books_from_results():
    analysis = load("results/protocol-a1/analysis.json")
    log_ppl = load("results/protocol-a1-validation.json")["recomputed"]["log_ppl"]
    mech = load("results/protocol-a1/mechanism.json")
    books = []
    for i, row in enumerate(analysis["books"]):
        lp = {k: log_ppl[str(row)][p] for k, p in POLICIES.items()}
        m = mech[f"book{row:03d}"]
        books.append({
            "row": row,
            "log_ppl": lp,
            "R": analysis["R_per_book"][i],
            "tok1_minus_sink1": analysis["tok1_minus_sink1_per_book"][i],
            "window_minus_sink1": lp["window"] - lp["sink1"],
            "window_minus_tok1": lp["window"] - lp["tok1"],
            "attn_token0": m["token0_mean"],
            "attn_tokens1_3": m["tokens1_3_mean"],
            "show": {
                "log_ppl": {k: f"{v:.3f}" for k, v in lp.items()},
                "R": f"{analysis['R_per_book'][i]:.3f}",
                "tok1_minus_sink1": f"{analysis['tok1_minus_sink1_per_book'][i]:.5f}",
                "window_minus_sink1": f"{lp['window'] - lp['sink1']:.3f}",
                "window_minus_tok1": f"{lp['window'] - lp['tok1']:.3f}",
                "attn_token0": f"{m['token0_mean']:.4f}",
                "attn_tokens1_3": f"{m['tokens1_3_mean']:.4f}",
            },
        })
    return books


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = load("claims.json")["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
            "site_claims": SITE_CLAIMS, "policies": POLICIES, "books": books_from_results()}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
