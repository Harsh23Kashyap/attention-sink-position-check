# Paper selection

Checked 2026-12-01. Quick depth (Harsh, 1 Dec): at most 2 candidates, first one that passes the feasibility gate wins. Each fact below was checked at the source. No paper was named or offered by the professor.

## Candidate 1: Efficient Streaming Language Models with Attention Sinks (StreamingLLM)

- Venue and year: ICLR 2024 (arXiv 2309.17453 v4, updated 2024-04-07)
- Authors: Guangxuan Xiao (MIT), Yuandong Tian (Meta AI), Beidi Chen (Carnegie Mellon University), Song Han (MIT, NVIDIA), Mike Lewis (Meta AI). Beidi Chen is author 3 of 5 with the CMU affiliation, verified in the author block of the arXiv LaTeX source (main.tex).
- Open-access URL: https://arxiv.org/abs/2309.17453
- Code: https://github.com/mit-han-lab/streaming-llm, commit 2e5042606d69933d88fbf909bd77907456b9b4dd, MIT License (LICENSE file read: "MIT License, Copyright (c) 2023 MIT HAN Lab"). Pure Python, about 950 lines, installed with pip.
- Data: PG19 test split, 100 books. Upstream deepmind/pg19 on Hugging Face is Apache-2.0 (card metadata). The script's mirror emozilla/pg19-test (revision c5e39bf32e33f9111323aa68d7d9000d22722035, one 24,874,679-byte parquet) carries no license of its own; the license is inherited from upstream and the books are Project Gutenberg texts.
- Model for the scaled run: EleutherAI/pythia-160m (Apache-2.0, safetensors available, revision 50f5173d932e8e61f858120bcb800b97af589f46). Pythia is one of the paper's four model families (GPT-NeoX architecture, RoPE).

Feasibility gate:

| Check | Result |
|---|---|
| Authorship | pass: CMU affiliation in the paper |
| Access | pass: arXiv PDF and LaTeX source downloaded |
| Artifact | pass: MIT-licensed pip code; the perplexity path is examples/eval_long_ppl.py plus streaming_llm/kv_cache.py |
| Data | pass: public PG19 test, 25 MB |
| Compute fit | pass (estimate, not measured): token-by-token perplexity with a 160M model on CPU; about 4,000 tokens per cache setting, 3 to 4 settings, estimated under 15 minutes per full pass including the clean rerun budget of a second pass |
| Scale | risk noted: the paper's Pythia-12B shows the smallest window-attention collapse of the four families (Table 2: 21.62 for 0+2048 against 12.09 for 4+2044, while Llama-2-7B goes from 3359.95 to 9.59). The sink effect at 160M parameters is unmeasured here and is the first thing the baseline must show. |
| Local LLM generation | none needed: the result is teacher-forced next-token loss, no sampling |
| Code changes needed | the script hard-codes device "cuda", loads in float16 with trust_remote_code=True, and pins transformers==4.33.0; a local runner must use CPU, float32 and no remote code |

Verdict: passes.

Substance scores (out of 100):

| Criterion | Max | Score | Reason |
|---|---|---|---|
| Scientific value | 30 | 25 | the attention sink observation is the core claim and is tested directly by the cache ablation |
| Centrality | 25 | 20 | Beidi Chen is a middle author; the paper sits in her efficient-inference line (KV cache, sparse attention) |
| Headroom | 20 | 14 | open questions the paper raises itself: how many sink tokens a model needs, and Table 6 shows a larger cache does not always lower perplexity |
| Scale invariance | 15 | 9 | the sink mechanism needs no scale, but the effect size varies by family and is smallest for Pythia |
| Application and fit | 10 | 8 | CPU-only, accuracy-style metric (perplexity), no timing claims needed |
| Total | 100 | 76 | |

## Candidate 2: H2O: Heavy-Hitter Oracle for Efficient Generative Inference of Large Language Models

- Venue and year: NeurIPS 2023 (arXiv 2306.14048)
- Authors: 12 authors with Beidi Chen last (author 12 of 12, per the arXiv record in the screen file; affiliation not re-verified because candidate 1 passed first).
- Code: https://github.com/FMInference/H2O. No LICENSE file was found at raw.githubusercontent.com on the main branch or the older default branch name (HTTP 404 for LICENSE and LICENSE.md). Without a license the code could only be used in private/.
- Data and compute: the accuracy experiments use OPT, LLaMA and GPT-NeoX models of 6.7B parameters and up; not checked further.

Verdict: not gated in full. Stopped once candidate 1 passed, per the speed-first rule. The missing license is already a mark against it.

## Chosen paper

Chosen paper: Efficient Streaming Language Models with Attention Sinks (arXiv 2309.17453 v4).

Why it won: it was the first candidate checked and it passes every gate item, with MIT-licensed pip code, a 25 MB public dataset and a perplexity result that a 160M model can compute on a CPU in minutes. The result to reproduce at small scale is the cache ablation of Table 1, Table 2 and Figure 3: window attention (0+y) against attention sinks plus a recent window (4+y), with the stated risk that the gap may be small for Pythia models.
