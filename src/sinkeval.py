"""Token-by-token perplexity of Pythia under KV-cache eviction policies.

Reimplements the cache policy of streaming_llm/kv_cache.py (MIT, mit-han-lab/streaming-llm at
2e5042606d69933d88fbf909bd77907456b9b4dd): keep a set of initial tokens plus the most recent ones.
Positions stay absolute (no pos-shift); every evaluated position is below the 2048-token
pre-training length, so no position is out of the trained range.
"""
import math
import os

import numpy as np
import pyarrow.parquet as pq
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, DynamicCache

ROOT = "../../cache"
MODEL_DIR = os.path.join(ROOT, "models/EleutherAI/pythia-160m@50f5173d932e8e61f858120bcb800b97af589f46")
DATA_FILE = os.path.join(ROOT, "datasets/pg19-test@c5e39bf32e33f9111323aa68d7d9000d22722035/test.parquet")

# name -> (indices of initial tokens kept, number of recent tokens kept); None keeps everything
POLICIES = {
    "dense": None,
    "window_0+128": ((), 128),
    "sink_1+127": ((0,), 127),
    "sink_4+124": ((0, 1, 2, 3), 124),
    "skip0_3+125": ((1, 2, 3), 125),
    "tok1_1+127": ((1,), 127),
}


def load_model():
    torch.manual_seed(0)
    tok = AutoTokenizer.from_pretrained(MODEL_DIR)
    model = AutoModelForCausalLM.from_pretrained(MODEL_DIR, dtype=torch.float32, use_safetensors=True)
    model.eval()
    return tok, model


def book_tokens(tok, book_index, n_tokens):
    table = pq.read_table(DATA_FILE, columns=["text"])
    text = table.column("text")[book_index].as_py()
    ids = tok(text[: n_tokens * 20], return_tensors="pt").input_ids[0]
    if ids.numel() < n_tokens:
        raise ValueError(f"book {book_index} has {ids.numel()} tokens, fewer than {n_tokens}")
    return ids[:n_tokens]


def keep_indices(seq_len, policy):
    """Cache slots to keep after a step; slots map 1:1 to absolute token positions held in `held`."""
    if policy is None:
        return None
    starts, recent = policy
    if seq_len <= len(starts) + recent:
        return None
    return list(starts), recent


def trim(cache, held, policy):
    """Drop cache entries per policy. `held` lists the absolute positions currently in the cache."""
    plan = keep_indices(len(held), policy)
    if plan is None:
        return held
    starts, recent = plan
    slots = [i for i, p in enumerate(held) if p in set(starts)]
    slots += list(range(len(held) - recent, len(held)))
    slots = sorted(set(slots))
    idx = torch.tensor(slots)
    for layer in cache.layers:
        layer.keys = layer.keys.index_select(2, idx)
        layer.values = layer.values.index_select(2, idx)
    return [held[i] for i in slots]


@torch.no_grad()
def token_nll(model, ids, policy):
    """NLL of ids[t+1] given the cache after feeding ids[0..t]; returns len(ids)-1 values."""
    cache = DynamicCache(config=model.config)
    held = []
    out = np.zeros(len(ids) - 1, dtype=np.float64)
    for t in range(len(ids) - 1):
        attn = torch.ones(1, len(held) + 1, dtype=torch.long)
        res = model(input_ids=ids[t].view(1, 1), position_ids=torch.tensor([[t]]), attention_mask=attn,
                    cache=cache, use_cache=True)
        cache = res.cache if getattr(res, "cache", None) is not None else res.past_key_values
        held.append(t)
        logp = torch.log_softmax(res.logits[0, -1].double(), dim=-1)
        out[t] = -logp[ids[t + 1]].item()
        held = trim(cache, held, policy)
    return out


def log_ppl(nll, start):
    """Mean NLL over predictions of tokens start+1 onward (index start in the nll array)."""
    return float(np.mean(nll[start:]))


def ppl(nll, start):
    return math.exp(log_ppl(nll, start))
