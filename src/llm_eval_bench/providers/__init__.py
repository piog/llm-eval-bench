from llm_eval_bench.models import ProviderConfig
from llm_eval_bench.providers.base import BaseProvider
from llm_eval_bench.providers.mock import MockProvider


def get_provider(config: ProviderConfig) -> BaseProvider:
    providers: dict[str, type[BaseProvider]] = {
        "mock": MockProvider,
    }
    try:
        provider_class = providers[config.name]
    except KeyError as exc:
        raise ValueError(f"Unsupported provider: {config.name}") from exc
    return provider_class(config)
