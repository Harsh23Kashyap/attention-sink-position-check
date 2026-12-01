"""Sealed evaluation run. Checks the seal, then evaluates the cohort, the mechanism check and the analysis."""
import os
import subprocess
import sys

sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

from drive import ENV, PKG, PY, run_books

# PG19 test books 2 to 17 by row order; books 0 and 1 are the development slice and are never scored here
COHORT = list(range(2, 18))
OUT = "results/protocol"


def main():
    if not os.path.exists(os.path.join(PKG, "results/freeze.json")):
        sys.exit("no seal: results/freeze.json missing")
    changed = integrity.check_seal(PKG)
    if changed:
        sys.exit("seal broken: " + "; ".join(changed))
    if os.path.exists(os.path.join(PKG, OUT)):
        sys.exit(f"refusing to overwrite {OUT}")
    run_books(COHORT, OUT)
    out = os.path.join(PKG, OUT)
    integrity.run_with_receipt([PY, os.path.join(PKG, "scripts/mechanism.py"), "--books", *map(str, COHORT), "--out", out],
                               os.path.join(out, "receipts", "mechanism.json.gz"), cwd=PKG, timeout=1800, env=ENV)
    subprocess.run([PY, os.path.join(PKG, "scripts/analyze.py"), out], check=True, env=ENV)


if __name__ == "__main__":
    main()
