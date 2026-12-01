# tests

test_sink.py checks which positions each cache policy keeps, that no eviction happens before the cache is full, the outcome rules of the analysis, and that the runners refuse to start without the seal or to overwrite results. Run from the package root: `environment/.venv/bin/python -m pytest tests -q`.
