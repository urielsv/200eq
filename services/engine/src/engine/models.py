"""Request and response models: the source of truth for the HTTP contract."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator
from pydantic.alias_generators import to_camel

MAX_HISTORY = 40


class ApiModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel, populate_by_name=True, extra="forbid", frozen=True
    )


class Candidate(ApiModel):
    """One point in Tuning Parameter space (ADR-0003)."""

    bass_db: Annotated[float, Field(ge=-6, le=6, description="Low shelf at 105 Hz, dB")]
    presence_db: Annotated[float, Field(ge=-4, le=4, description="Peak, Q 1.0, dB")]
    presence_hz: Annotated[float, Field(ge=2000, le=5000, description="Presence peak centre, Hz")]
    treble_db: Annotated[float, Field(ge=-4, le=4, description="High shelf at 9 kHz, dB")]
    balance_db: Annotated[float, Field(ge=-2, le=2, description="Right minus left, dB")]


Answer = Literal["a", "b", "inaudible"]


class HistoryEntry(ApiModel):
    a: Candidate
    b: Candidate
    answer: Answer

    @model_validator(mode="after")
    def _distinct(self) -> HistoryEntry:
        if self.a == self.b:
            raise ValueError("a Comparison needs two different Candidates")
        return self


class EngineConfig(ApiModel):
    pairing: Literal["free", "incumbent"] = Field(
        default="free",
        description="free: EUBO over both Candidates; incumbent: incumbent vs EUBO challenger",
    )


class NextRequest(ApiModel):
    engine_version: str
    history: Annotated[list[HistoryEntry], Field(max_length=MAX_HISTORY)]
    config: EngineConfig = EngineConfig()


class ComparisonResponse(ApiModel):
    kind: Literal["comparison"] = "comparison"
    a: Candidate
    b: Candidate
    repeat_of: int | None = Field(
        default=None, description="Index of the history entry this pair repeats, swapped"
    )
    incumbent: Candidate | None = Field(
        default=None, description="Posterior-mean best Candidate; null during warm-up"
    )


class Health(ApiModel):
    status: Literal["ok"] = "ok"
    engine_version: str
