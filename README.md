# Attention sink position check on Pythia-160m

An independent study of Efficient Streaming Language Models with Attention Sinks (Xiao, Tian, Chen, Han, Lewis; ICLR 2024; arXiv 2309.17453v4). It reruns the paper's cache ablation at small scale and tests one narrow extension, all on a laptop CPU.

## The question

The paper's ablations always keep a prefix of initial tokens, and none drops token 0 while keeping later ones. With a one-entry sink in a 128-entry KV cache, does it matter whether that entry is token 0 or token 1?

## Finding

Evidence: actual local execution under AMENDMENT-1 (8 books), checked by separately implemented local validation (27 of 27 checks pass, 10 of 10 planted corruptions rejected).

- Token 1 alone worked as well as token 0 alone. The registered hypothesis ("the sink is token 0") failed; under the registered rules the outcome is "any early token works".
- Endpoint R = (L_window minus L_tok1) / (L_window minus L_sink1), with L the log perplexity over predictions 129 to 2,047 (1,919 per book). Mean R was 1.024 (95% bootstrap CI 1.015 to 1.035, n = 8 PG19 test books).
- L_tok1 minus L_sink1 averaged -0.0139 nats (CI -0.0188 to -0.0086), inside the registered 0.03-nat equivalence margin.
- Control: window attention with no initial token was worse than token 0 alone by 0.578 nats on average, on 8 of 8 books.
- Mechanism check: token 0 received 0.084 to 0.099 of dense attention on 7 of 8 books, against 0.30 to 0.39 for tokens 1 to 3 combined; row 5 was a tie.

## What was reproduced, extended and measured

- Reproduced (actual local execution, books 0 and 1, 2,048 tokens, 128-entry cache): window attention loses badly and keeping initial tokens restores most of the loss. Perplexity on book 0: dense 18.82, window_0+128 36.73, sink_1+127 21.50, sink_4+124 20.57. All 3 items fell within the tolerance stated in BASELINE_FIDELITY.md before the run.
- Extended and measured: the token-1 policy (tok1_1+127) against the token-0 policy (sink_1+127), registered and sealed in PROTOCOL.md, then cut to 8 books by AMENDMENT-1.md.
- The website lets a reader pick any of the 8 books and compare the policies on measured log perplexity. It does not run the model.

## Limits

- Not the registered design: AMENDMENT-1 cut the cohort from 16 books to 8 (rows 2 to 9) for the compute budget, and rows 6 to 9 ran under 3 of the 6 sealed policies. Power is lower than planned.
- One model (Pythia-160m, float32, CPU), one budget (128 entries, one sink), 2,048 tokens per book, one dataset. The paper's streaming results use models from 2.8B up and much longer streams.
- This code keeps absolute positions 0 to 2,047; the paper's StreamingLLM assigns positions within the cache.
- Rows 2 to 5 come from the stopped sealed run. The amendment chose the cut by row order without opening those values; whether the agent that was killed saw them is not known.
- The mechanism check compares one token with three combined. Per token, the gap is smaller.

## Unrun

- The full sealed cohort, rows 2 to 17 under 6 policies (about 4 h of CPU at the observed speed).
- Clean reruns of rows 8 and 9, of rows 2 to 5 under all 6 policies, and of the mechanism check. Commands are in results/rerun.json.

## Install and run

Needs Python 3.11 and uv 0.11 or later for the study, and Node with npm for the site (Node v24.18.0 was used here). See environment/README.md for the model and data downloads (Pythia-160m and PG19 test, pinned revisions and sha256 in FEASIBILITY.md).

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest tests -q
environment/.venv/bin/python -B validate/validate_protocol_a1.py
environment/.venv/bin/python -B validate/compare_rerun.py
cd website && npm ci && npm run build && npm run check && npm run preview
```

The amended run is `scripts/run_amendment1.py`; it refuses to overwrite results/protocol-a1. Toolkit paths in scripts/ and the cache path in src/sinkeval.py are absolute paths on the machine that ran the study, so set them before running on another machine.

## Evidence labels

`actual local execution` for runs on this machine, `locally frozen` for the sealed protocol, `separately implemented local validation` for validate/, `clean rerun` for results/rerun.json, `unrun` for anything not run.

## Licenses and credits

Our code is MIT (LICENSE). streaming-llm (MIT) was read for reference and its cache policy reimplemented; Pythia-160m is Apache 2.0; PG19 is Apache 2.0. Details in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap.

An independent study of Efficient Streaming Language Models with Attention Sinks; not affiliated with or endorsed by its authors.
