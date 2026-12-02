"""Chooses the next Comparison from the history: Sobol warm-up, then PairwiseGP + EUBO."""

from __future__ import annotations

import hashlib

import numpy as np

from engine.gp import FitFailedError, propose
from engine.models import Candidate, ComparisonResponse, HistoryEntry, NextRequest
from engine.sampler import MIN_SEPARATION_JND, warmup_pair

WARMUP_PAIRS = 4


def history_seed(history: list[HistoryEntry]) -> int:
    """A stable seed derived from the history, so identical histories give identical answers."""
    canonical = "[" + ",".join(e.model_dump_json(by_alias=True) for e in history) + "]"
    return int.from_bytes(hashlib.sha256(canonical.encode()).digest()[:8], "big")


def next_comparison(req: NextRequest) -> ComparisonResponse:
    seed = history_seed(req.history)
    incumbent = None
    first, second = warmup_pair(len(req.history))
    if len(req.history) >= WARMUP_PAIRS:
        try:
            proposal = propose(req.history, seed, req.config.pairing, MIN_SEPARATION_JND)
            first, second = proposal.a, proposal.b
            incumbent = Candidate.model_validate(proposal.incumbent)
        except FitFailedError:
            pass  # Not enough distinct evidence yet: keep exploring with a space-filling pair.
    if np.random.default_rng(seed).random() < 0.5:
        first, second = second, first
    return ComparisonResponse(
        a=Candidate.model_validate(first),
        b=Candidate.model_validate(second),
        incumbent=incumbent,
    )
