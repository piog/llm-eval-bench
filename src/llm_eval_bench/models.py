from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


CaseKind = Literal["qa", "json", "rag"]


class ProviderConfig(BaseModel):
    name: str
    model: str


class ContextDocument(BaseModel):
    title: str
    text: str


class Rubric(BaseModel):
    must_include: list[str] = Field(default_factory=list)


class EvalCase(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    kind: CaseKind
    input: str
    expected_text: str | None = None
    expected_json: dict[str, Any] | None = None
    eval_schema: dict[str, Any] | None = Field(default=None, alias="schema")
    contexts: list[ContextDocument] = Field(default_factory=list)
    expected_context_keywords: list[str] = Field(default_factory=list)
    rubric: Rubric = Field(default_factory=Rubric)
    tags: list[str] = Field(default_factory=list)

    @field_validator("expected_text")
    @classmethod
    def qa_and_rag_need_expected_text(cls, value: str | None, info: Any) -> str | None:
        kind = info.data.get("kind")
        if kind in {"qa", "rag"} and not value:
            raise ValueError(f"kind '{kind}' requires expected_text")
        return value

    @field_validator("expected_json")
    @classmethod
    def json_needs_expected_json(cls, value: dict[str, Any] | None, info: Any) -> dict[str, Any] | None:
        kind = info.data.get("kind")
        if kind == "json" and not value:
            raise ValueError("kind 'json' requires expected_json")
        return value


class EvalDataset(BaseModel):
    name: str
    provider: ProviderConfig
    metadata: dict[str, Any] = Field(default_factory=dict)
    settings: dict[str, Any] = Field(default_factory=dict)
    cases: list[EvalCase]


@dataclass(slots=True)
class ProviderResponse:
    text: str
    json_output: dict[str, Any] | None
    contexts: list[ContextDocument]
    prompt_tokens: int
    completion_tokens: int
    latency_ms: float
    cost_usd: float
    model: str
    raw: dict[str, Any] = field(default_factory=dict)


class CaseResult(BaseModel):
    case_id: str
    kind: CaseKind
    input: str
    expected_text: str | None
    actual_text: str
    expected_json: dict[str, Any] | None
    actual_json: dict[str, Any] | None
    score: float
    passed: bool
    metrics: dict[str, float | bool]
    tags: list[str]
    model: str
    latency_ms: float
    estimated_cost_usd: float


class SummaryResult(BaseModel):
    dataset_name: str
    provider_name: str
    model: str
    total_cases: int
    pass_rate: float
    average_score: float
    average_latency_ms: float
    total_estimated_cost_usd: float
    tag_breakdown: dict[str, float]


class BenchmarkResult(BaseModel):
    summary: SummaryResult
    cases: list[CaseResult]

    def write_json(self, target: Path) -> None:
        target.write_text(self.model_dump_json(indent=2), encoding="utf-8")
