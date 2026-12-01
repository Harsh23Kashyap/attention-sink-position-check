# Data and licenses

| Item | Source | Revision | License | Where it lives |
|---|---|---|---|---|
| Our code (src, scripts, tests, validate, website) | this package | n/a | MIT (LICENSE) | in the package |
| Pythia-160m weights and tokenizer | https://huggingface.co/EleutherAI/pythia-160m | 50f5173d932e8e61f858120bcb800b97af589f46 | Apache-2.0 | shared cache, not in the package; download steps in environment/README.md |
| PG19 test split | https://huggingface.co/datasets/emozilla/pg19-test (mirror of https://huggingface.co/datasets/deepmind/pg19) | c5e39bf32e33f9111323aa68d7d9000d22722035 | no license stated on the mirror; upstream PG19 is Apache-2.0 | shared cache, not in the package |
| Saved outputs (results/) | produced here from the two inputs above | n/a | MIT, same as our code | in the package (about 1 MB) |
| Paper text and figures | https://arxiv.org/abs/2309.17453v4 | v4 | arXiv non-exclusive distribution licence | not redistributed; cited only |
| StreamingLLM code | https://github.com/mit-han-lab/streaming-llm | 2e5042606d69933d88fbf909bd77907456b9b4dd | MIT | read for reference, not copied; see THIRD_PARTY_NOTICES.md |

The results files hold per-token negative log-likelihoods and attention shares, not book text. No personal data is used.
