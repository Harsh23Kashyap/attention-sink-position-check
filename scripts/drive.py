"""Run eval_book.py once per book with a gzip receipt and a JSONL progress line per book."""
import os
import sys
import time

sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

PKG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PY = os.path.join(PKG, "environment/.venv/bin/python")
# no credentials and no network for the model or tokenizer
ENV = {"PATH": "/usr/bin:/bin", "HOME": os.path.join(PKG, "environment/.home"), "HF_HUB_OFFLINE": "1",
       "TRANSFORMERS_OFFLINE": "1", "TOKENIZERS_PARALLELISM": "false"}


def run_books(books, out_rel):
    out = os.path.join(PKG, out_rel)
    os.makedirs(os.path.join(out, "receipts"), exist_ok=True)
    for b in books:
        receipt = os.path.join(out, "receipts", f"book{b:03d}.json.gz")
        if os.path.exists(receipt):
            sys.exit(f"refusing to overwrite {receipt}")
        r = integrity.run_with_receipt([PY, os.path.join(PKG, "scripts/eval_book.py"), "--book", str(b), "--out", out],
                                       receipt, cwd=PKG, timeout=1800, env=ENV)
        integrity.append_progress(os.path.join(out, "progress.jsonl"),
                                  {"book": b, "returncode": r["returncode"], "seconds": r["seconds"],
                                   "at": time.strftime("%Y-%m-%dT%H:%M:%S")})
        if r["returncode"] != 0:
            sys.exit(f"book {b} failed; see {receipt}")
