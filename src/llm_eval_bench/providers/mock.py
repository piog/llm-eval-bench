from __future__ import annotations

import json

from llm_eval_bench.models import ContextDocument, EvalCase, ProviderConfig, ProviderResponse
from llm_eval_bench.providers.base import BaseProvider


class MockProvider(BaseProvider):
    def __init__(self, config: ProviderConfig) -> None:
        super().__init__(config)

    def generate(self, case: EvalCase) -> ProviderResponse:
        if case.kind == "qa":
            text = case.expected_text or ""
        elif case.kind == "json":
            text = json.dumps(case.expected_json or {}, indent=None, sort_keys=True)
        else:
            text = case.expected_text or ""

        contexts = case.contexts or []
        prompt_tokens = max(12, len(case.input.split()) * 2)
        completion_tokens = max(8, len(text.split()) * 2)
        latency_ms = float(180 + (len(case.input) % 70))
        cost_usd = round((prompt_tokens * 0.0000025) + (completion_tokens * 0.000005), 6)

        return ProviderResponse(
            text=text,
            json_output=case.expected_json if case.kind == "json" else None,
            contexts=[ContextDocument(title=item.title, text=item.text) for item in contexts],
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            latency_ms=latency_ms,
            cost_usd=cost_usd,
            model=self.config.model,
            raw={"provider": self.config.name},
        )
