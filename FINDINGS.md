# Findings: is the attention sink token 0 in Pythia-160m?

Paper: Efficient Streaming Language Models with Attention Sinks (Xiao, Tian, Chen, Han, Lewis; ICLR 2024; arXiv 2309.17453v4). The paper's ablations always keep a prefix of initial tokens. None drops token 0 while keeping later tokens. This package asks one narrow question: with a one-entry sink in a 128-entry KV cache, does it matter whether that entry is token 0 or token 1?

## Primary result

Evidence: actual local execution under AMENDMENT-1 (8 books), checked by separately implemented local validation (27 of 27 checks pass).

- On Pythia-160m, keeping token 1 alone works as well as keeping token 0 alone. The registered hypothesis ("the sink is token 0") failed, and the outcome under the registered rules is "any early token works".
- Endpoint R = (L_window minus L_tok1) / (L_window minus L_sink1), where L is log perplexity over predictions 129 to 2,047 (1,919 per book). Mean R was 1.024 (95% bootstrap CI 1.015 to 1.035, n = 8 books). Per book, R ran from 1.000 to 1.048. The target for "position-0 sink" was an upper bound below 0.5, and the observed upper bound was 1.035.
- L_tok1 minus L_sink1 averaged -0.0139 nats (CI -0.0188 to -0.0086). That interval lies inside the registered 0.03-nat equivalence margin. Token 1 alone scored lower than token 0 alone on 8 of 8 books, but on row 5 the gap was 0.00001 nats, which is a tie.

## Control

- Window attention with no initial token (window_0+128), against token 0 alone (sink_1+127), at the same 128-entry budget: the window was worse by 0.578 nats on average (per book 0.481 to 0.689) and worse on 8 of 8 books. So the paper's ordering shows up at 160M. The question about which early token is kept is a fair one at this scale, and the tie above is not a no-effect result.

## Mechanism check

- Dense attention share, queries 1,024 to 2,047, layers 2 to 11, heads averaged. Token 0 received 0.084 to 0.099 of attention on 7 of 8 books, against 0.30 to 0.39 for tokens 1 to 3 combined. Row 5 was a tie (0.2304 against 0.2304). The registered prediction was that token 0 would hold the larger share on most books. Token 0 held the larger share on 0 of 8 books.

## Secondary measures (rows 2 to 5 only, n = 4, no intervals)

- Tokens 1 to 3 against tokens 0 to 3 (skip0_3+125 minus sink_4+124): -0.0055 to 0.0045 nats.
- Four sinks against one (sink_4+124 minus sink_1+127): -0.020 to 0.005 nats. Four initial tokens did no better than one by more than 0.02 nats on these 4 books.

## What failed

- The registered hypothesis and its mechanism both failed: token 0 is not the sole sink in this model, and it does not carry most of the attention on early positions.
- The sealed run (16 books under 6 policies) stopped after 4 of 16 books when the agent running it lost its AWS credentials. The books that finished took 815 to 990 s each, about twice the registered estimate.

## Limits

- This is not the registered design. AMENDMENT-1 cut the cohort from 16 books to 8 (rows 2 to 9) for the compute budget. Rows 6 to 9 ran under 3 policies only. Power is lower: the planned 95% half-width on mean R rises from 0.25 to about 0.35 under the registered spread assumption. The observed interval is much narrower (half-width about 0.01), so the result clears the precision floor. The cohort is still 8 books from one dataset.
- Exposure: rows 2 to 5 come from the stopped sealed run. The amendment stage did not open their values before choosing the cut, and the cut follows row order. Whether the agent that was killed read the printed values is not known.
- One model (Pythia-160m, float32, CPU), one budget (128 entries, one sink), 2,048 tokens per book, PG19 test. The paper's streaming results use models from 2.8B up and much longer streams. These results say nothing about those.
- Setup difference: this code keeps absolute positions 0 to 2,047. The paper's StreamingLLM assigns positions within the cache. The comparison stays within the 2,048-token context Pythia was trained on, but it is not the paper's exact cache.
- The mechanism check compares one token with three. Divided by 3, tokens 1 to 3 average 0.101 to 0.132 per token on 7 books against 0.084 to 0.099 for token 0, so the per-token gap is smaller than the combined one.

## Agreement with the paper

This does not contradict the paper. The paper says initial tokens act as sinks by position and that one initial token already suffices for Pythia-12B. It does not claim the sink is token 0 alone. Token 1 is also an initial token. The finding narrows the paper's statement for this small model: position 0 is not special here, and any one early token restores most of the window gap.

## Reruns and checks

- Clean rerun: rows 6 and 7 under the 3 amended policies, in the same locked environment, gave bit-identical per-token NLL on 6 of 6 policy runs and identical R on 2 of 2 books.
- Separately implemented local validation recomputed every reported number from the saved per-token arrays. It rejected 10 of 10 planted corruptions.

## Unrun

- Full sealed cohort, rows 2 to 17 under 6 policies (about 4 h of CPU at the observed speed). run_protocol.py refuses while results/protocol/ exists, so this needs a later amendment with a fresh output directory: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_protocol.py`
- Clean rerun of rows 8 and 9, rows 2 to 5 under all 6 policies, and the mechanism check. Exact commands are in results/rerun.json under "unrun".
