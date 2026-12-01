# Ideas

## Candidates

1. Position 0 or the first few: drop token 0 but keep tokens 1 to 3 (skip0_3+y) and compare with keeping token 0 alone (1+y) and with window attention (0+y), on Pythia-160m. Mechanism: if the sink is the softmax dump at the one position every query can see, losing that position should cost nearly as much as losing all initial tokens.
2. Sink count against window size: measure 1+y against 4+y for y in {64, 128, 256} on Pythia-160m, to test the paper's Section 4.5 reading that small models do not use their context, by checking whether the gap from extra sinks grows as the window shrinks.
3. Position handling: run 4+y with absolute positions against in-cache positions (pos-shift) at the same cache size, to resolve the open question of which one Table 2 used and how much of the window collapse it explains.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is H2O (arXiv 2306.14048), which keeps tokens by accumulated attention score rather than by position. Inside the StreamingLLM paper itself, Table 1 replaces the content of the first four tokens while keeping their positions, and every cache ablation keeps a contiguous prefix; none drops token 0 alone. That is the only basis for calling candidate 1 open, and it is a statement about one paper, not about the literature.

## Chosen hypothesis

Candidate 1, in the form fixed after the development slice. On Pythia-160m with a 128-entry cache and absolute positions, the attention sink is token 0: keeping token 1 alone (tok1_1+127) recovers less than half of the log-perplexity gap between window attention (window_0+128) and keeping token 0 alone (sink_1+127), at the same cache budget.

Recovery fraction per book: R = (L_window minus L_tok1) / (L_window minus L_sink1), where L is the mean next-token NLL (log perplexity) over the 1,919 scored predictions of the book.

Why the form changed: the first design compared tokens 1 to 3 (three entries) against token 0 (one entry). On development book 0, skip0_3+125 scored 20.53 against 21.50 for sink_1+127 and 20.57 for sink_4+124, so three early tokens without token 0 already matched four with it. That comparison mixes position with sink count; tok1_1+127 holds the count at one. skip0_3+125 against sink_4+124 stays as a secondary measure.

Outcomes that can be told apart:

- Position-0 sink: mean R below 0.5 with the 95% interval upper bound below 0.5.
- Any early token works: mean R of 0.8 or more, or the paired difference L_tok1 minus L_sink1 within the 0.03-nat equivalence margin in PROTOCOL.md.
- Inconclusive: anything else, reported as such.

Mechanism check: with the dense cache, the share of attention that queries at positions 1,024 to 2,047 put on token 0, averaged over heads in layers 2 to 11, against the share on tokens 1 to 3. The position-0 reading predicts the token-0 share is the larger one.
