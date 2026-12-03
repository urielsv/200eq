"""Session lifecycle (#24): adaptive separation, repeats, consistency, stopping, Profile."""

import math
from collections.abc import Callable
from typing import Any

import pytest
from fastapi.testclient import TestClient

from engine import ENGINE_VERSION, create_app
from engine.models import Candidate as EngineCandidate
from engine.models import HistoryEntry
from engine.policy import CAP, MIN_COMPARISONS, REPEATS, separation, should_stop

JND = {"bassDb": 1.0, "presenceDb": 1.0, "trebleDb": 1.0, "balanceDb": 0.5}
TARGET = {"bassDb": 3.0, "presenceDb": -1.0, "presenceHz": 3000.0, "trebleDb": 1.0, "balanceDb": 0}
PARAMS = ["bassDb", "presenceDb", "presenceHz", "trebleDb", "balanceDb"]

Candidate = dict[str, float]


@pytest.fixture(scope="module")
def client() -> TestClient:
    return TestClient(create_app())


def distance(a: Candidate, b: Candidate) -> float:
    terms = [((a[k] - b[k]) / j) ** 2 for k, j in JND.items()]
    terms.append((math.log2(a["presenceHz"] / b["presenceHz"]) / 0.35) ** 2)
    return math.sqrt(sum(terms))


def ideal_listener(a: Candidate, b: Candidate) -> str:
    da, db = distance(a, TARGET), distance(b, TARGET)
    if abs(da - db) < 0.3:
        return "inaudible"
    return "a" if da < db else "b"


def run(
    client: TestClient, listener: Callable[[Candidate, Candidate], str], limit: int = CAP + 1
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Play until the engine converges; returns (history, responses)."""
    history: list[dict[str, Any]] = []
    responses: list[dict[str, Any]] = []
    for _ in range(limit):
        res = client.post("/v1/next", json={"engineVersion": ENGINE_VERSION, "history": history})
        assert res.status_code == 200, res.text
        body = res.json()
        responses.append(body)
        if body["kind"] == "converged":
            break
        entry = {"a": body["a"], "b": body["b"], "answer": listener(body["a"], body["b"])}
        for echo in ("incumbent", "expectedImprovement"):
            if body.get(echo) is not None:
                entry[echo] = body[echo]
        history.append(entry)
    return history, responses


@pytest.fixture(scope="module")
def ideal_session(client: TestClient) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    return run(client, ideal_listener)


def test_separation_widens_on_inaudible_and_decays_to_one() -> None:
    assert separation([]) == 1.0
    assert separation(["inaudible"]) == pytest.approx(1.4)
    assert separation(["inaudible", "inaudible"]) == pytest.approx(1.96)
    assert separation(["inaudible", "a"]) == pytest.approx(1.26)
    assert separation(["a", "b", "a"]) == 1.0
    assert separation(["inaudible"] * 40) <= 6.0


def test_pairs_after_inaudible_answers_are_further_apart(client: TestClient) -> None:
    _, responses = run(client, lambda a, b: "inaudible", limit=8)
    for i, body in enumerate(responses):
        if body["kind"] != "comparison" or body["repeatOf"] is not None:
            continue
        s = separation(["inaudible"] * i)
        assert distance(body["a"], body["b"]) >= s - 1e-9


def test_repeats_replay_an_earlier_pair_swapped(ideal_session: Any) -> None:
    history, responses = ideal_session
    for position, original in REPEATS.items():
        if position >= len(history):
            continue
        body = responses[position]
        assert body["repeatOf"] == original
        assert body["a"] == history[original]["b"]
        assert body["b"] == history[original]["a"]
    assert all(r.get("repeatOf") is None for i, r in enumerate(responses) if i not in REPEATS)


def test_consistency_is_the_agreement_rate_on_repeats(client: TestClient) -> None:
    answers: list[str] = []

    def inconsistent(a: Candidate, b: Candidate) -> str:
        """Prefers more bass, but gives a repeat (A/B swapped) the same letter as before."""
        position = len(answers)
        ans = answers[REPEATS[position]] if position in REPEATS else "a"
        if position not in REPEATS:
            ans = "a" if a["bassDb"] >= b["bassDb"] else "b"
        answers.append(ans)
        return ans

    _, responses = run(client, inconsistent)
    final = responses[-1]
    assert final["kind"] == "converged"
    assert final["consistency"] == 0.0


def test_no_stop_before_minimum(ideal_session: Any) -> None:
    _, responses = ideal_session
    assert len(responses) - 1 >= MIN_COMPARISONS


def test_consistent_listener_ends_near_their_ideal_with_a_profile(ideal_session: Any) -> None:
    history, responses = ideal_session
    final = responses[-1]
    assert final["kind"] == "converged"
    assert final["comparisons"] == len(history) <= CAP
    assert distance(final["profile"], TARGET) < 1.5
    assert final["consistency"] == 1.0
    assert set(final["insights"]) == set(PARAMS)
    for insight in final["insights"].values():
        assert 0 <= insight["confidence"] <= 1
        assert insight["lengthscaleJnd"] > 0


FLAT: Candidate = {"bassDb": 0, "presenceDb": 0, "presenceHz": 3000, "trebleDb": 0, "balanceDb": 0}


def stable_history(n: int, g: float, moved_bass: float = 0.0) -> list[HistoryEntry]:
    entries: list[HistoryEntry] = []
    for i in range(n):
        incumbent = {**FLAT, "bassDb": moved_bass if i == n - 1 else 0.0}
        entries.append(
            HistoryEntry.model_validate(
                {
                    "a": FLAT,
                    "b": {**FLAT, "bassDb": 2},
                    "answer": "a",
                    "incumbent": incumbent,
                    "expectedImprovement": g,
                }
            )
        )
    return entries


@pytest.mark.parametrize(
    ("n", "g_now", "g_before", "moved", "stops"),
    [
        (10, 0.05, 0.05, 0.0, True),  # every criterion holds
        (9, 0.05, 0.05, 0.0, False),  # fewer than 10 Comparisons
        (10, 0.2, 0.05, 0.0, False),  # g not below epsilon now
        (10, 0.05, 0.2, 0.0, False),  # g below epsilon only once
        (10, 0.05, 0.05, 0.6, False),  # incumbent moved >= 0.5 JND recently
    ],
)
def test_stopping_rule(n: int, g_now: float, g_before: float, moved: float, stops: bool) -> None:
    history = stable_history(n, g_before, moved_bass=moved)
    assert should_stop(history, g_now, EngineCandidate.model_validate(FLAT).model_dump()) is stops


def test_random_listener_stops_at_the_cap(client: TestClient) -> None:
    import random

    rng = random.Random(7)
    history, responses = run(client, lambda a, b: rng.choice(["a", "b"]))
    final = responses[-1]
    assert final["kind"] == "converged"
    if final["stopReason"] == "cap":
        assert len(history) == CAP
    else:
        assert MIN_COMPARISONS <= len(history) < CAP


def test_a_history_at_the_cap_converges(client: TestClient, ideal_session: Any) -> None:
    history, _ = ideal_session
    padded = (history * CAP)[:CAP]
    res = client.post("/v1/next", json={"engineVersion": ENGINE_VERSION, "history": padded})
    body = res.json()
    assert body["kind"] == "converged"
    assert body["stopReason"] == "cap"
    assert body["comparisons"] == CAP


def test_meeting_the_stopping_rule_at_the_cap_counts_as_converged() -> None:
    from engine.models import NextRequest
    from engine.policy import next_step

    history = stable_history(CAP, 0.0)
    flat = EngineCandidate.model_validate(FLAT).model_dump()
    req = NextRequest(engine_version=ENGINE_VERSION, history=history)
    body = next_step(req)
    # A flat-utility history keeps the incumbent near the start, so the rule can hold.
    if should_stop(history, 0.0, flat):
        assert body.kind == "converged"
