# Baseline fidelity

Written 2026-12-01 before the baseline ran. Evidence label for the run: actual local execution on the development slice.

## Reported

Paper: Efficient Streaming Language Models with Attention Sinks (arXiv 2309.17453v4), Table 2, 400K tokens of concatenated PG19 test, perplexity by cache x+y (x initial tokens, y recent tokens):

- Pythia-12B: 0+2048 21.62; 1+2047 11.95; 4+2044 12.09.
- Falcon-7B: 17.90; 12.12; 12.12. MPT-7B: 460.29; 14.99; 14.99. Llama-2-7B (cache 4096): 3359.95; 11.88; 9.59.

The ordering to reproduce: window attention (0+y) has higher perplexity than any setting that keeps at least one initial token, and 1+y and 4+y are close for Pythia (11.95 against 12.09, a 1.2% difference). The authors release code but no per-token outputs or logs, so this is a scaled rerun, not a replay.

## Ours

| Setting | Paper | Here |
|---|---|---|
| Model | Pythia-12B | Pythia-160m (EleutherAI, revision 50f5173d932e8e61f858120bcb800b97af589f46, safetensors), float32, CPU |
| Text | 400K tokens of the 100 test books concatenated | first 2,048 tokens of each book separately; development slice is books 0 and 1 |
| Cache | 2,048 (1,024 in Figure 3) | 128, so evictions start at token 128 and 1,919 of 2,047 predictions are scored per book |
| Positions | in-cache positions (pos-shift) for the streaming method; Table 2 does not state which was used | absolute positions, all below the 2,048 pre-training length |
| Code | examples/eval_long_ppl.py with streaming_llm/kv_cache.py | src/sinkeval.py, a reimplementation of the same keep-start-plus-recent slicing on the transformers 5.24.1 cache |
| Extra policies | none | dense (no eviction) as a reference, and skip0_3+125 (tokens 1 to 3 kept, token 0 dropped) for the next stage |

Correctness check run before the baseline: on book 0, 300 tokens, token-by-token dense NLL matches a single full forward pass within 0.0021 nats per token (max absolute difference over 299 tokens), and the 4+124 policy matches it exactly before the first eviction.

## Tolerance

Stated before running. Absolute perplexity is not comparable across a 75x smaller model, a 16x smaller cache and per-book text, so the tolerance is on the ordering and on relative gaps:

1. On each of the 2 development books, ppl(window_0+128) is higher than ppl(sink_4+124) and higher than ppl(sink_1+127).
2. |ppl(sink_1+127) / ppl(sink_4+124) minus 1| is at most 0.05 on each book (the paper's Pythia gap is 0.012).
3. ppl(sink_4+124) is within 25% of ppl(dense) on each book (in the paper, StreamingLLM tracks the recompute reference in Figure 3).

All three hold: reproduced in ordering. Item 1 fails on either book: the sink effect is absent at this scale and window size, and the extension design must change before the seal. Items 2 or 3 fail with item 1 holding: partly reproduced, reported as a discrepancy.

## Verdict

Run 2026-12-01, actual local execution, books 0 and 1 of the PG19 test mirror, 1,919 scored predictions per book. Receipts in results/baseline/receipts/, progress in results/baseline/progress.jsonl, driver log in results/baseline-driver.log.

| Policy | Book 0 ppl | Book 1 ppl |
|---|---|---|
| dense | 18.82 | 44.47 |
| window_0+128 | 36.73 | 98.49 |
| sink_1+127 | 21.50 | 49.53 |
| sink_4+124 | 20.57 | 48.57 |
| skip0_3+125 | 20.53 | 48.74 |

1. Window above both sink policies on 2 of 2 books: holds.
2. sink_1 over sink_4 minus 1: 0.045 and 0.020, both at most 0.05: holds. The paper's Pythia-12B has 1+y slightly lower than 4+y (11.95 against 12.09); here 4+y is slightly lower on both books, so the sign of this small gap differs.
3. sink_4 over dense: 1.093 and 1.092, both within 1.25: holds.

Verdict: within tolerance; the ordering is reproduced at 160M with a 128-entry cache. The window collapse here (perplexity ratio 1.79 and 2.03 against sink_4+124) is close to the paper's Pythia-12B ratio of 1.79 (21.62 against 12.09). This was run with the five policies listed; the tok1_1+127 policy was added to src/sinkeval.py after book 0 finished (see PROTOCOL.md), and book 1 ran in a process that had already loaded the five-policy version, so neither development book has a tok1 score.
