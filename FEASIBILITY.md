# Feasibility

Checked 2026-12-01 on an Apple silicon Mac (macOS 25.6), CPU only.

## Tools

- uv 0.11.31 (Homebrew), Python 3.11.15 managed by uv.
- Pins (environment/pyproject.toml, resolved in environment/uv.lock): torch 2.15.0, transformers 5.24.1, safetensors 0.8.0, numpy 2.4.6, pyarrow 26.0.1, pytest 9.0.2.
- No npm and no release binaries are used.

## Install commands used

```
cd environment
uv lock
uv sync
```

## Pinned inputs

| Input | Source and revision | Local path (shared cache) | sha256 |
|---|---|---|---|
| Pythia-160m weights | huggingface.co/EleutherAI/pythia-160m, revision 50f5173d932e8e61f858120bcb800b97af589f46, model.safetensors | cache/models/EleutherAI/pythia-160m@50f5...46/model.safetensors | 29d2e457a664e41c12c735f20a36dc0956a665f614a54ce5db21a32e75965270 |
| Pythia-160m config | same revision, config.json | same folder | 76eb275107220e450d31258f792a2efcbee109d8b62ae0088260057dec06362f |
| Pythia-160m tokenizer | same revision, tokenizer.json | same folder | c24618a1b3e6a38167beff1c72cffd126c3a66254347304b50547d12c5f25624 |
| PG19 test | huggingface.co/datasets/emozilla/pg19-test, revision c5e39bf32e33f9111323aa68d7d9000d22722035, data/test-00000-of-00001-29a571947c0b5ccc.parquet, 24,874,679 bytes | cache/datasets/pg19-test@c5e3...35/test.parquet | 9aae5ddf035760257458cff08d2575d78a15f84eff867af7a87eff0681b01bfc |

The mirror carries no license of its own; upstream deepmind/pg19 is Apache-2.0 and the texts are Project Gutenberg books.

## Third-party code

The cache policy of mit-han-lab/streaming-llm (MIT, commit 2e5042606d69933d88fbf909bd77907456b9b4dd) is reimplemented in src/sinkeval.py, not copied, because the original script hard-codes CUDA, float16, trust_remote_code=True and transformers 4.33.0, and its Pythia branch checks model_type "pythia" while Pythia's model_type is "gpt_neox".

## Preflight results

- Token-by-token dense NLL against a single full forward pass, book 0, 300 tokens: max absolute difference 0.0021 nats over 299 predictions (actual local execution).
- 4+124 policy against the same reference before any eviction: identical.
- Speed: 300 tokens per policy in 9.3 to 9.7 s, about 31 ms per token. One book (2,048 tokens, 5 policies) is about 5 minutes; 20 books is about 1 hour 45 minutes of CPU.
- Disk: package working data under 50 MB (per-token NLL arrays); model and data live in the shared cache.
