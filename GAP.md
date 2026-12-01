# Gap

Paper: Efficient Streaming Language Models with Attention Sinks (Xiao, Tian, Chen, Han, Lewis; ICLR 2024; arXiv 2309.17453v4).

## Demonstrated

- Window attention (keep only the last L tokens' KV) makes perplexity jump once the first token leaves the cache; keeping 4 initial tokens plus a rolling window restores it. Data: PG19 test, 400K concatenated tokens (Table 2), 20K tokens (Figure 3), first book for Llama-2-13B (Table 1). Models: Llama-2, Falcon, MPT, Pythia, 7B to 70B (Pythia 2.8B to 12B).
- The initial tokens matter by position, not content: four "\n" tokens restore Llama-2-13B perplexity to 5.60 against 5.40 for the real tokens and 5158.07 for window attention (Table 1).
- Assumption stated in Section 3.1: models need several sink tokens because pre-training had no consistent start token; one learnable sink token added at pre-training lets a 160M model use a single sink (Section 3.3, trained from scratch).
- For Pythia-12B the collapse is the smallest of the four families (21.62 against 12.09) and one initial token is already enough (1+2047 11.95 against 4+2044 12.09).

## Reproducible here

- The cache ablation on Pythia-160m (one of the paper's model families, released by EleutherAI, Apache-2.0) on CPU, token by token, with the policies 0+y, 1+y and 4+y, and a dense reference. Measured cost: about 31 ms per token per policy (300 tokens in 9.3 to 9.7 s), so one 2,048-token book under 5 policies takes about 5 minutes.
- Not reproducible here: 7B+ models, the 400K-token stream, the 22.2x speed claim (A6000 timing), and the pre-training with a sink token.

## Weakness

- The paper does not separate "the first position" from "the first few positions". All ablations keep a prefix (tokens 0..x-1). Since Pythia has no BOS token and 1+y nearly matches 4+y, the evidence is consistent with the sink being token 0 alone, but no experiment drops token 0 while keeping tokens 1 to 3.
- Table 2 does not say whether pos-shift was on, so it is unclear how much of the window collapse comes from position handling.
- Scale: the smallest model evaluated for the streaming claim is 2.8B (Pythia family in Figure 3 and appendix). Whether a 160M model shows the same sink dependence is unmeasured in the paper.

## Prior work

- Within the paper: Table 1 swaps the content of the first four tokens but keeps their positions; Section 3.3 adds a dedicated sink token in pre-training. Neither drops position 0 while keeping positions 1 to 3.
- Later work: not searched (quick depth). The closest related paper met in the reading is H2O (NeurIPS 2023, arXiv 2306.14048, Beidi Chen last author), which keeps heavy-hitter tokens by accumulated attention rather than by position; whether it isolates token 0 was not checked.

## Outcomes

- Useful: on Pythia-160m, keeping token 1 alone (tok1_1+127) recovers less than half of the window-attention gap that keeping token 0 alone (sink_1+127) recovers. That locates the sink at position 0 for this model.
- Tie: tok1_1+127 and sink_1+127 land within the equivalence margin of each other (any early token serves). Reported as a result about this model, not as a failure. Development book 0 already points this way for three tokens: skip0_3+125 scored 20.53 against 20.57 for sink_4+124.
- Failure: the baseline ordering (window above sinks) does not appear at 160M with a 128-token cache; then the question cannot be asked at this scale and the package reports that instead.
