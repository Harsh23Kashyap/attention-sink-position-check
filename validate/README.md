# validate

Written separately from the producer code and importing nothing from src/ or scripts/.

- validate_protocol_a1.py: recomputes log perplexity, R, the paired differences, the counts, the outcome rule and the mechanism means from the 8 saved book arrays, checks seal hashes and cohort membership, and runs 10 planted corruptions. Writes results/protocol-a1-validation.json.
- compare_rerun.py: compares the clean rerun in results/rerun-1 with the original rows 6 and 7. Writes results/rerun.json.

Run with the project environment: `environment/.venv/bin/python -B validate/validate_protocol_a1.py`.
