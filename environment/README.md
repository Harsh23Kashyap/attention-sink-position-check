# Environment setup on a fresh machine

Needs uv (0.11 or later) and about 1 GB of disk for the virtual environment plus 360 MB for inputs.

1. Install the pinned environment:

   ```
   cd environment
   uv sync --frozen
   ```

2. Put the inputs where src/sinkeval.py expects them (paths are under the shared cache folder `../../cache` relative to the package root, set in `ROOT` in src/sinkeval.py):

   - `cache/models/EleutherAI/pythia-160m@50f5173d932e8e61f858120bcb800b97af589f46/`: config.json, model.safetensors, tokenizer.json, tokenizer_config.json, special_tokens_map.json from huggingface.co/EleutherAI/pythia-160m at that revision.
   - `cache/datasets/pg19-test@c5e39bf32e33f9111323aa68d7d9000d22722035/test.parquet`: from huggingface.co/datasets/emozilla/pg19-test/resolve/c5e39bf32e33f9111323aa68d7d9000d22722035/data/test-00000-of-00001-29a571947c0b5ccc.parquet

3. Check the sha256 values listed in FEASIBILITY.md (`shasum -a 256 <file>`).

4. Run the tests: `environment/.venv/bin/python -m pytest tests -q` from the package root.

The runners set HF_HUB_OFFLINE=1 and a package-local HOME, so nothing is fetched at run time and no credentials are visible to the model code.
