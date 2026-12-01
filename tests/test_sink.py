import json
import os
import subprocess
import sys

import numpy as np
import pytest
import torch

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import analyze  # noqa: E402
import sinkeval  # noqa: E402


class FakeLayer:
    def __init__(self, n):
        self.keys = torch.arange(n, dtype=torch.float32).view(1, 1, n, 1)
        self.values = self.keys.clone()


class FakeCache:
    def __init__(self, n):
        self.layers = [FakeLayer(n), FakeLayer(n)]


def run_policy(policy, steps):
    cache, held = FakeCache(0), []
    for t in range(steps):
        for layer in cache.layers:
            layer.keys = torch.cat([layer.keys, torch.full((1, 1, 1, 1), float(t))], 2)
            layer.values = layer.keys.clone()
        held.append(t)
        held = sinkeval.trim(cache, held, policy)
    return cache, held


@pytest.mark.parametrize("name,expect_start", [("window_0+128", []), ("sink_1+127", [0]),
                                               ("sink_4+124", [0, 1, 2, 3]), ("skip0_3+125", [1, 2, 3]), ("tok1_1+127", [1])])
def test_policy_keeps_start_and_recent(name, expect_start):
    starts, recent = sinkeval.POLICIES[name]
    cache, held = run_policy(sinkeval.POLICIES[name], 300)
    assert held == expect_start + list(range(300 - recent, 300))
    assert len(held) == 128
    assert cache.layers[0].keys.view(-1).tolist() == [float(p) for p in held]


def test_dense_keeps_all():
    _, held = run_policy(None, 200)
    assert held == list(range(200))


def test_no_eviction_before_full():
    _, held = run_policy(sinkeval.POLICIES["sink_4+124"], 128)
    assert held == list(range(128))


def rows(win, s1, s4, t1, n=10):
    return [{"window_0+128": win, "sink_1+127": s1, "sink_4+124": s4, "skip0_3+125": s4, "tok1_1+127": t1, "dense": s1}
            for _ in range(n)]


def test_outcome_position0():
    res = analyze.analyze(rows(3.5, 3.0, 3.0, 3.45))
    assert res["outcome"] == "position-0 sink"
    assert res["R_mean"] == pytest.approx(0.1)


def test_outcome_any_token():
    assert analyze.analyze(rows(3.5, 3.0, 3.0, 3.0))["outcome"] == "any early token works"


def test_outcome_no_baseline():
    assert analyze.analyze(rows(3.0, 3.1, 3.1, 3.0))["outcome"].startswith("inconclusive")


def test_protocol_refuses_without_seal(tmp_path):
    if os.path.exists(os.path.join(PKG, "results/freeze.json")):
        pytest.skip("package is sealed; the seal path is checked by prt gate freeze")
    r = subprocess.run([sys.executable, os.path.join(PKG, "scripts/run_protocol.py")], capture_output=True, text=True)
    assert r.returncode != 0 and "no seal" in r.stderr


def test_eval_book_refuses_overwrite(tmp_path):
    (tmp_path / "book005.json").write_text("{}")
    r = subprocess.run([sys.executable, os.path.join(PKG, "scripts/eval_book.py"), "--book", "5", "--out", str(tmp_path)],
                       capture_output=True, text=True)
    assert r.returncode != 0 and "refusing to overwrite" in r.stderr


def test_analyze_refuses_overwrite(tmp_path):
    (tmp_path / "analysis.json").write_text("{}")
    with pytest.raises(SystemExit):
        analyze.main(str(tmp_path))
