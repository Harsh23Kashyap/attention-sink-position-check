# Exposure ledger

Every look at data before the seal, so the sealed cohort stays unseen.

| Date | Data | What was looked at | Why |
|---|---|---|---|
| 2026-12-01 | PG19 test book 0, first 300 tokens | per-token NLL, dense and sink_4+124, against a full forward pass | correctness check of the token-by-token loop |
| 2026-12-01 | PG19 test books 0 and 1, first 2,048 tokens | perplexity under all 5 policies | development slice baseline and discriminating-power check |
| 2026-12-01 | PG19 test book 0, first 400 tokens | mechanism check smoke test (queries 200 to 399, layers 2 to 11): token-0 share 0.054, tokens 1 to 3 share 0.386 | check that scripts/mechanism.py runs |

Books 2 to 17 (the evaluation cohort) were not tokenized, scored or read before the seal. The parquet file was opened by row index only.
