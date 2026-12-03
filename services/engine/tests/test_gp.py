"""PairwiseGP + EUBO pair selection, exercised through the HTTP contract."""

import math
import statistics
import time
from collections.abc import Callable
from typing import Any

import pytest
from fastapi.testclient import TestClient

from engine import ENGINE_VERSION, create_app

WARMUP = 4
JND = {"bassDb": 1.0, "presenceDb": 1.0, "trebleDb": 1.0, "balanceDb": 0.5}
RANGES = {
    "bassDb": (-6.0, 6.0),
    "presenceDb": (-4.0, 4.0),
    "presenceHz": (2000.0, 5000.0),
    "trebleDb": (-4.0, 4.0),
    "balanceDb": (-2.0, 2.0),
}
TARGET = {"bassDb": 4.0, "presenceDb": -2.0, "presenceHz": 3000.0, "trebleDb": 1.0, "balanceDb": 0}

Candidate = dict[str, float]
Listener = Callable[[Candidate, Candidate], str]


@pytest.fixture(scope="module")
def client() -> TestClient:
    return TestClient(create_app())


def distance(a: Candidate, b: Candidate) -> float:
    terms = [((a[k] - b[k]) / j) ** 2 for k, j in JND.items()]
    terms.append((math.log2(a["presenceHz"] / b["presenceHz"]) / 0.35) ** 2)
    return math.sqrt(sum(terms))


def bowl_listener(a: Candidate, b: Candidate) -> str:
    """A noise-free synthetic listener whose ideal is TARGET."""
    return "a" if distance(a, TARGET) < distance(b, TARGET) else "b"


def session(
    client: TestClient, listener: Listener, n: int, config: dict[str, Any] | None = None
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    history: list[dict[str, Any]] = []
    extra = {"config": config} if config else {}
    body: dict[str, Any] = {}
    for _ in range(n + 1):
        res = client.post(
            "/v1/next", json={"engineVersion": ENGINE_VERSION, "history": history, **extra}
        )
        assert res.status_code == 200, res.text
        body = res.json()
        if len(history) == n or body["kind"] == "converged":
            break
        history.append({"a": body["a"], "b": body["b"], "answer": listener(body["a"], body["b"])})
    return history, body


def assert_valid_pair(a: Candidate, b: Candidate) -> None:
    for name, (lo, hi) in RANGES.items():
        assert lo <= a[name] <= hi
        assert lo <= b[name] <= hi
    assert distance(a, b) >= 1.0


def test_warmup_has_no_incumbent(client: TestClient) -> None:
    _, body = session(client, bowl_listener, WARMUP - 1)
    assert body["incumbent"] is None


@pytest.mark.parametrize("pairing", ["free", "incumbent"])
def test_gp_pairs_respect_ranges_and_separation(client: TestClient, pairing: str) -> None:
    history, last = session(client, bowl_listener, 12, {"pairing": pairing})
    for entry in [*history, last]:
        assert_valid_pair(entry["a"], entry["b"])
    assert last["incumbent"] is not None


def test_incumbent_mode_plays_the_incumbent(client: TestClient) -> None:
    _, body = session(client, bowl_listener, 9, {"pairing": "incumbent"})  # 8 is a repeat
    assert body["incumbent"] in (body["a"], body["b"])


def test_inaudible_answers_are_accepted_by_the_model(client: TestClient) -> None:
    _, body = session(client, lambda a, b: "inaudible", 7)
    assert_valid_pair(body["a"], body["b"])


def test_identical_histories_give_identical_gp_responses(client: TestClient) -> None:
    history, _ = session(client, bowl_listener, 7)
    payload = {"engineVersion": ENGINE_VERSION, "history": history}
    first = client.post("/v1/next", json=payload).content
    second = TestClient(create_app()).post("/v1/next", json=payload).content
    assert first == second


def test_incumbent_approaches_a_consistent_listeners_ideal(client: TestClient) -> None:
    _, body = session(client, bowl_listener, 20)
    assert distance(body["incumbent"], TARGET) < 2.5


@pytest.mark.perf
def test_latency_at_40_comparisons_is_recorded(client: TestClient) -> None:
    """Worst case: the largest accepted history, which fits the model and computes insights."""
    history, _ = session(client, bowl_listener, 39)
    # Sessions end by the cap, so pad with re-answered pairs up to the 40-entry request limit.
    heard = len(history)
    while len(history) < 39:
        e = history[len(history) % heard]
        history.append({**e, "answer": bowl_listener(e["a"], e["b"])})
    payload = {"engineVersion": ENGINE_VERSION, "history": history}
    times: list[float] = []
    for _ in range(10):
        t0 = time.perf_counter()
        client.post("/v1/next", json=payload)
        times.append(time.perf_counter() - t0)
    p95 = statistics.quantiles(times, n=20)[-1]
    print(f"\n/v1/next at 39 Comparisons: median {statistics.median(times):.3f}s, p95 {p95:.3f}s")
    assert p95 < 5.0, "far beyond the 1 s budget; recorded, only gated against pathologies"
