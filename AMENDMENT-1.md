# AMENDMENT-1: cohort cut for the compute budget

Written 2026-12-01, before the amended run started. Sealed files are unchanged (results/freeze.json still matches).

## Reason

Compute budget. The whole package has a cap of about 2 hours (Harsh, 1 Dec). The sealed run needs 16 books under 6 policies. Registration estimated 8.5 minutes per book (about 2 h 15 min); the books that finished took 815 to 990 s each (about 15 minutes), so the full cohort would need about 4 hours of CPU.

## State of the sealed run when this was written

The orchestrator note said the sealed run had not started. That is wrong. The package shows the sealed runner (scripts/run_protocol.py) started and wrote results/protocol/ with complete outputs for rows 2, 3, 4 and 5 (4 of 16 books, all 6 policies, receipts and progress lines, last at 20:51:07). It then stopped during row 6 when the agent running it was killed by an AWS credential expiry. Row 6 has no receipt and no output file. The directory is kept as it is, as a stopped attempt.

Exposure: this stage did not open the per-book result values (book002.json to book005.json, the .npz files or the stdout in the receipts) before writing this amendment. Only file names, sizes, progress lines (return codes and seconds) and the empty driver log were read. Whether the previous agent read the printed values is not known; the driver log (results/protocol-driver.log) is empty. The cut below is fixed by row order and does not depend on any result value.

## Amended cohort

- Rows 2 to 9 (8 books) in file order, the first 8 rows of the sealed cohort rule.
- Rows 2 to 5: the sealed run's first outputs in results/protocol/, used as they are.
- Rows 6 to 9: new run in results/protocol-a1/, three policies only: window_0+128, sink_1+127 and tok1_1+127 (the policies the primary endpoint and the baseline ordering check need). Same model, data, token count, scoring window and sinkeval.py code as the sealed run.
- Heavy-slot estimate: 3 policies at about 150 s each is about 7.5 minutes per book, so about 30 minutes for 4 books, plus the mechanism check (5 minutes or less), about 35 minutes in total.

## What stays the same

- Primary endpoint: mean R = (L_window minus L_tok1) / (L_window minus L_sink1), with the target mean R below 0.5 and the 95% bootstrap upper bound below 0.5.
- Bootstrap: percentile, 10,000 resamples, seed 20261201 (imported from the sealed scripts/analyze.py).
- Equivalence margin: 0.03 nats on the mean of L_tok1 minus L_sink1.
- Outcome rules, scaled to n = 8: baseline ordering needs L_window above L_sink1 on at least 80% of books (7 of 8, from 13 of 16); the discordant-pair floor of 12 of 16 becomes 6 of 8 in one direction, applied before "position-0 sink" is called. The sealed analyze.py does not apply this floor; scripts/a1_analyze.py applies it as PROTOCOL.md states it.
- Mechanism check: the sealed scripts/mechanism.py, unchanged, on rows 2 to 9 (dense attention share on token 0 and on tokens 1 to 3, queries 1,024 to 2,047, layers 2 to 11).

## What is lost

- Lower power. With n = 8 instead of 16, the expected 95% half-width on mean R under the registered assumption (standard deviation 0.5 across books) is about 1.96 x 0.5 / 8^0.5 = 0.35, against the registered floor of 0.25. A true R of 0.2 may no longer give an upper bound below 0.5. The tie half-width rises from 0.020 to about 0.028 nats, nearly the whole 0.03 margin, so an "any early token works" call through the equivalence route is unlikely unless the true difference is close to 0. An "inconclusive" outcome is more likely than in the sealed design.
- Secondary L_skip0_3 minus L_sink4 and L_sink4 minus L_sink1 exist only for rows 2 to 5 (n = 4) and are reported per book, without intervals.
- Dense perplexity exists only for rows 2 to 5.

## New code (not sealed; written for this amendment)

- scripts/a1_eval_book.py: eval_book.py restricted to the three policies.
- scripts/run_amendment1.py: checks the seal, refuses to overwrite results/protocol-a1, one gzip receipt per book and one for the mechanism check, JSONL progress, then the analysis.
- scripts/a1_analyze.py: writes results/protocol-a1/analysis.json.

Command: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_amendment1.py`

## Unrun

- The full sealed cohort (rows 2 to 17, 6 policies, mechanism check, sealed analysis). scripts/run_protocol.py refuses to start while results/protocol/ exists, so a full sealed run needs a fresh directory under a later amendment; the sealed command is `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_protocol.py` (about 4 hours of CPU at the observed speed).
- Rows 10 to 17, and policies dense, sink_4+124 and skip0_3+125 on rows 6 to 9.
