# src

sinkeval.py: loads Pythia-160m and PG19 test books from the shared cache (path in ROOT), runs token-by-token decoding with a keep-start-plus-recent KV cache at absolute positions, and returns per-token negative log-likelihood for each cache policy. Policy names follow name_x+y, for example sink_1+127 keeps token 0 and the 127 most recent tokens.
