"""Engine HTTP contract: the seam every engine behaviour is tested through."""

import math
from typing import Any

import pytest
from fastapi.testclient import TestClient

from engine import ENGINE_VERSION, create_app

JND = {"bassDb": 1.0, "presenceDb": 1.0, "trebleDb": 1.0, "balanceDb": 0.5}
PRESENCE_JND_OCT = 0.35
RANGES = {
    "bassDb": (-6.0, 6.0),
    "presenceDb": (-4.0, 4.0),
    "presenceHz": (2000.0, 5000.0),
    "trebleDb": (-4.0, 4.0),
    "balanceDb": (-2.0, 2.0),
}


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app())


def jnd_distance(a: dict[str, float], b: dict[str, float]) -> float:
    terms = [((a[k] - b[k]) / jnd) ** 2 for k, jnd in JND.items()]
    terms.append((math.log2(a["presenceHz"] / b["presenceHz"]) / PRESENCE_JND_OCT) ** 2)
    return math.sqrt(sum(terms))


def next_(client: TestClient, history: list[dict[str, Any]], **extra: Any) -> Any:
    return client.post(
        "/v1/next", json={"engineVersion": ENGINE_VERSION, "history": history, **extra}
    )


def play(client: TestClient, answers: list[str]) -> list[dict[str, Any]]:
    """Answer a run of Comparisons and return the resulting history."""
    history: list[dict[str, Any]] = []
    for answer in answers:
        body = next_(client, history).json()
        history.append({"a": body["a"], "b": body["b"], "answer": answer})
    return history


def test_healthz_reports_engine_version(client: TestClient) -> None:
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "engineVersion": ENGINE_VERSION}


def test_first_comparison_has_two_candidates_within_ranges(client: TestClient) -> None:
    res = next_(client, [])
    assert res.status_code == 200
    body = res.json()
    assert body["kind"] == "comparison"
    assert body["repeatOf"] is None
    for key in ("a", "b"):
        for name, (lo, hi) in RANGES.items():
            assert lo <= body[key][name] <= hi, (key, name, body[key][name])


def test_candidates_are_at_least_one_jnd_apart_for_a_session(client: TestClient) -> None:
    history = play(client, ["a", "b", "inaudible"] * 4)
    for entry in history:
        assert jnd_distance(entry["a"], entry["b"]) >= 1.0


def test_same_history_gives_identical_response(client: TestClient) -> None:
    history = play(client, ["a", "b", "a"])
    first = next_(client, history).content
    second = next_(TestClient(create_app()), history).content
    assert first == second


def test_ab_order_depends_on_history(client: TestClient) -> None:
    """The A/B order is shuffled from the history hash, so different answers reorder pairs."""
    orders: set[tuple[float, float]] = set()
    for answers in (["a"] * 4, ["b"] * 4, ["inaudible"] * 4, ["a", "b"] * 2):
        body = next_(client, play(client, answers)).json()
        orders.add((body["a"]["bassDb"], body["b"]["bassDb"]))
    assert len(orders) > 1


def test_unknown_engine_version_is_409_problem(client: TestClient) -> None:
    res = client.post("/v1/next", json={"engineVersion": "0.0.0-nope", "history": []})
    assert res.status_code == 409
    assert res.headers["content-type"] == "application/problem+json"
    problem = res.json()
    assert problem["status"] == 409
    assert problem["title"]
    assert problem["engineVersion"] == ENGINE_VERSION


MALFORMED: list[dict[str, Any]] = [
    {"history": []},
    {"engineVersion": ENGINE_VERSION, "history": [{"a": {}, "b": {}, "answer": "a"}]},
    {"engineVersion": ENGINE_VERSION, "history": "nope"},
]


@pytest.mark.parametrize("payload", MALFORMED)
def test_malformed_request_is_422_problem(client: TestClient, payload: dict[str, Any]) -> None:
    res = client.post("/v1/next", json=payload)
    assert res.status_code == 422
    assert res.headers["content-type"] == "application/problem+json"
    assert res.json()["errors"]


def test_history_longer_than_40_is_rejected(client: TestClient) -> None:
    history = play(client, ["a"]) * 41
    res = next_(client, history)
    assert res.status_code == 422


def test_out_of_range_candidate_is_rejected(client: TestClient) -> None:
    history = play(client, ["a"])
    history[0]["a"]["bassDb"] = 9.0
    assert next_(client, history).status_code == 422


def test_unknown_answer_is_rejected(client: TestClient) -> None:
    history = play(client, ["a"])
    history[0]["answer"] = "tie"
    assert next_(client, history).status_code == 422


def test_unknown_route_is_problem(client: TestClient) -> None:
    res = client.get("/nope")
    assert res.status_code == 404
    assert res.headers["content-type"] == "application/problem+json"


def test_cors_allows_local_web_origin(client: TestClient) -> None:
    res = client.options(
        "/v1/next",
        headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"},
    )
    assert res.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_wrong_method_keeps_allow_header(client: TestClient) -> None:
    res = client.get("/v1/next")
    assert res.status_code == 405
    assert res.headers["content-type"] == "application/problem+json"
    assert res.headers["allow"] == "POST"


def test_entry_comparing_a_candidate_with_itself_is_rejected(client: TestClient) -> None:
    history = play(client, ["a"])
    history[0]["b"] = history[0]["a"]
    assert next_(client, history).status_code == 422


def test_history_the_model_cannot_fit_still_gets_a_valid_pair(client: TestClient) -> None:
    """Four repeats of one pair give PairwiseGP too little to fit; the engine must not 500."""
    flat = {"bassDb": 0, "presenceDb": 0, "presenceHz": 3000, "trebleDb": 0, "balanceDb": 0}
    history = [{"a": flat, "b": {**flat, "bassDb": 0.5}, "answer": "a"}] * 4
    res = next_(client, history)
    assert res.status_code == 200
    body = res.json()
    assert jnd_distance(body["a"], body["b"]) >= 1.0
