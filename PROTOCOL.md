# Protocol: is the attention sink token 0 in Pythia-160m?

## Status at registration

UNRUN; locally frozen. Registered 2026-12-01 after the development slice baseline (books 0 and 1). The extension has not run. Sealed files: this protocol, src/sinkeval.py, scripts/eval_book.py, scripts/drive.py, scripts/run_protocol.py, scripts/mechanism.py, scripts/analyze.py, tests/test_sink.py, environment/pyproject.toml, environment/uv.lock.

## Question

With a one-entry sink budget in a streaming KV cache, does it matter for Pythia-160m whether that entry is token 0 or token 1?

## Hypothesis

The sink is token 0. Keeping token 1 alone (tok1_1+127) recovers less than half of the log-perplexity gap between window attention (window_0+128) and keeping token 0 alone (sink_1+127), at the same 128-entry budget. Mechanism: Pythia has no BOS token, so the only position every query can see from the start of training is position 0; the softmax spare mass learns to land there.

## Data

PG19 test split, mirror emozilla/pg19-test at revision c5e39bf32e33f9111323aa68d7d9000d22722035 (sha256 in FEASIBILITY.md), rows in file order. Per book: the first 2,048 tokens of the Pythia tokenizer output on the book text.

## Evaluation cohort

Rule fixed now: rows 2 to 17 (16 books). Rows 0 and 1 were the development slice and are excluded. A book with fewer than 2,048 tokens would stop the run (eval_book.py raises), and is handled under Failure handling. Size choice: see the Analysis plan.

## Methods

Pythia-160m (revision 50f5173d932e8e61f858120bcb800b97af589f46), float32, CPU. Token-by-token decoding with a KV cache, absolute positions 0 to 2,047. After each step the cache is trimmed per policy (src/sinkeval.py): dense (no trimming), window_0+128, sink_1+127, sink_4+124, skip0_3+125, tok1_1+127. Each book's score per policy is the mean next-token NLL over predictions 129 to 2,047 (1,919 predictions); the first 128 are identical across policies and are dropped.

## Control

window_0+128 (no initial tokens) and sink_1+127 (token 0 alone), each with the same 128-entry cache budget, so tok1_1+127 is compared against both ends with equal memory and an equal sink count. sink_4+124 is the paper's configuration and dense is the no-eviction reference.

## Primary endpoint

Mean over the 16 books of R = (L_window minus L_tok1) / (L_window minus L_sink1). Target for "position-0 sink": mean R below 0.5 with the 95% bootstrap upper bound below 0.5.

## Analysis plan

- Independent unit: the book (n = 16). Tokens within a book are not treated as independent.
- Interval: percentile bootstrap over books, 10,000 resamples, seed 20261201 (scripts/analyze.py).
- Equivalence margin for a tie between tok1_1+127 and sink_1+127: 0.03 nats on the mean paired difference (about 3% in perplexity). A smaller margin could not be resolved at n = 16 (see below).
- Outcomes: "position-0 sink" if the R interval upper bound is below 0.5; "any early token works" if mean R is at least 0.8 or the 95% interval of L_tok1 minus L_sink1 lies inside plus or minus 0.03; "inconclusive" otherwise, or if fewer than 80% of books (13 of 16) show L_window above L_sink1.
- Discordant-pair floor: the per-book sign of L_tok1 minus L_sink1 is reported; at least 12 of 16 books in one direction is required before calling "position-0 sink".
- Minimum detectable effect and sample size: from the development slice (see Discriminating power below).

### Discriminating power

Calculated 2026-12-01 from development books 0 and 1, before the seal.

- Ordering: window_0+128 minus sink_1+127 was 0.536 and 0.687 nats (mean 0.61), against a within-book standard error of 0.043 and 0.049 (64-token blocks, 29 blocks per book). The design shows the paper's ordering with a margin of more than 10 standard errors on each book.
- Endpoint resolution: the noise on one book's R from within-book error is about 0.05 x 1.4 / 0.61 = 0.11. Between-book spread of R is unknown because tok1_1+127 was not run on the development slice; the plan assumes a standard deviation of 0.5 across books (4.5 times the within-book noise). The precision floor is a 95% half-width of 0.25 on mean R, so that a true R of 0.2 gives an upper bound below 0.5 and a true R of 1.0 a lower bound above 0.75. n = (1.96 x 0.5 / 0.25)^2 = 15.4, so 16 books.
- Tie resolution: sink_4+124 minus sink_1+127 was 0.044 and 0.020 nats across the 2 books, a spread of about 0.017. Assuming 0.04 across books for L_tok1 minus L_sink1, the 95% half-width at n = 16 is 1.96 x 0.04 / 4 = 0.020, which fits inside the 0.03 margin if the true difference is under 0.01. A 0.01-nat margin (the first draft) could not be resolved at this size and was widened before the seal.
- Development hint against the hypothesis, recorded before the seal: a 400-token smoke test of the mechanism check on book 0 put 0.054 of attention on token 0 and 0.386 on tokens 1 to 3 (layers 2 to 11, queries 200 to 399). The hypothesis is kept as registered; the outcome rules above decide.
- Design changes made here, before the seal: primary comparison moved from skip0_3+125 to tok1_1+127 (sink count held at one), cohort cut from 20 to 16 books, equivalence margin widened from 0.01 to 0.03 nats.

## Secondary measures

- Mechanism check (scripts/mechanism.py): dense attention share on token 0 and on tokens 1 to 3, queries 1,024 to 2,047, heads averaged, layers 2 to 11, per cohort book. The position-0 reading predicts the token-0 share is the larger one on most books.
- L_skip0_3 minus L_sink4 (tokens 1 to 3 against tokens 0 to 3), L_sink4 minus L_sink1 (the paper's 1 against 4 sinks) and L_window minus L_sink1 per book.
- Perplexity per policy per book.

## Costs

CPU only. The development books took 412 and 423 s for 5 policies (75 to 86 s per policy). With 6 policies, about 8.5 minutes per book, so about 2 hours 15 minutes for 16 books, plus a few minutes for the mechanism check. Under 50 MB of outputs.

## Rerun tolerance

The run is deterministic on CPU in float32. A clean rerun must match each book's log perplexity per policy within 1e-4 nats and the primary endpoint within 0.005.

## Failure handling

A failed book stops the run; its receipt and progress line are kept. A correction is written as AMENDMENT-1.md with a new output directory (results/protocol-a1). A book shorter than 2,048 tokens is replaced by the next row (22, 23, ...) in order, recorded in the amendment. Results already written are never overwritten.

## Validation scope

A separate validator recomputes R, the paired differences and the bootstrap intervals from the per-token NLL arrays (book*.npz) without importing the producer modules. It does not rerun the model.

## Unrun

- The full protocol run: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_protocol.py`
- pos-shift (in-cache positions) and cache sizes other than 128: not part of this protocol.
- Any model other than Pythia-160m.
