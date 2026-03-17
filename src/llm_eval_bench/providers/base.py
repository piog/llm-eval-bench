from __future__ import annotations

from abc import ABC, abstractmethod

from llm_eval_bench.models import EvalCase, ProviderConfig, ProviderResponse


class BaseProvider(ABC):
    def __init__(self, config: ProviderConfig) -> None:
        self.config = config

    @abstractmethod
    def generate(self, case: EvalCase) -> ProviderResponse:
        raise NotImplementedError
