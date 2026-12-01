# Third-party notices

- Unslop, by Damir Sokolovsky (https://heydamir.design/unslop), CC BY 4.0, commit 620163e. Its signs list was used to review the site design (website/UNSLOP_REVIEW.md). No Unslop text or code is copied into the site.
- streaming-llm (mit-han-lab), MIT License, commit 2e5042606d69933d88fbf909bd77907456b9b4dd. Read for reference; the cache policy is reimplemented in src/sinkeval.py.
- Python dependencies, installed from environment/uv.lock and not copied into the package: torch 2.15.0 (BSD-3-Clause), transformers 5.24.1 (Apache-2.0), safetensors 0.8.0 (Apache-2.0), numpy 2.4.6 (BSD-3-Clause), pyarrow 26.0.1 (Apache-2.0), pytest 9.0.2 (MIT).
- Pythia-160m (EleutherAI), Apache-2.0, and PG19 (DeepMind), Apache-2.0. Used as inputs, not redistributed.
- Site build tools: Vite and TypeScript (MIT), installed as dev dependencies and not shipped in website/dist.
