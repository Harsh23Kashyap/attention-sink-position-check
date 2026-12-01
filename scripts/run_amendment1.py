"""AMENDMENT-1 run: checks the seal, evaluates rows 6 to 9 under 3 policies, runs the sealed mechanism check on rows 2 to 9, then the amended analysis."""
import os
import subprocess
import sys
import time

sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

from drive import ENV, PKG, PY

NEW_ROWS = list(range(6, 10))
MECH_ROWS = list(range(2, 10))
OUT = os.path.join(PKG, "results/protocol-a1")


def main():
    changed = integrity.check_seal(PKG)
    if changed:
        sys.exit("seal broken: " + "; ".join(changed))
    if os.path.exists(OUT):
        sys.exit(f"refusing to overwrite {OUT}")
    os.makedirs(os.path.join(OUT, "receipts"))
    progress = os.path.join(OUT, "progress.jsonl")
    for b in NEW_ROWS:
        receipt = os.path.join(OUT, "receipts", f"book{b:03d}.json.gz")
        r = integrity.run_with_receipt([PY, os.path.join(PKG, "scripts/a1_eval_book.py"), "--book", str(b), "--out", OUT],
                                       receipt, cwd=PKG, timeout=1800, env=ENV)
        integrity.append_progress(progress, {"book": b, "returncode": r["returncode"], "seconds": r["seconds"], "at": time.strftime("%Y-%m-%dT%H:%M:%S")})
        if r["returncode"] != 0:
            sys.exit(f"book {b} failed; see {receipt}")
    r = integrity.run_with_receipt([PY, os.path.join(PKG, "scripts/mechanism.py"), "--books", *map(str, MECH_ROWS), "--out", OUT],
                                   os.path.join(OUT, "receipts", "mechanism.json.gz"), cwd=PKG, timeout=1800, env=ENV)
    integrity.append_progress(progress, {"step": "mechanism", "returncode": r["returncode"], "seconds": r["seconds"], "at": time.strftime("%Y-%m-%dT%H:%M:%S")})
    if r["returncode"] != 0:
        sys.exit("mechanism check failed; see receipts/mechanism.json.gz")
    subprocess.run([PY, os.path.join(PKG, "scripts/a1_analyze.py"), PKG], check=True, env=ENV)


if __name__ == "__main__":
    main()
