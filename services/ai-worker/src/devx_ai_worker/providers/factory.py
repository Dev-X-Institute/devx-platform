from __future__ import annotations

import os
from functools import lru_cache

from devx_ai_worker.providers.base import AIProvider
from devx_ai_worker.providers.mock import MockProvider
from devx_ai_worker.providers.openai_compatible import OpenAICompatibleProvider


def create_provider() -> AIProvider:
    provider_name = os.getenv("AI_PROVIDER", "mock").strip().lower()
    if provider_name == "mock":
        return MockProvider()
    if provider_name in {"openai", "openai_compatible"}:
        api_key = os.getenv("OPENAI_API_KEY", "")
        model = os.getenv("AI_MODEL", "")
        base_url = os.getenv("OPENAI_BASE_URL", "").strip() or None
        return _create_openai_compatible_provider(api_key, model, base_url)
    raise RuntimeError(f"Unsupported AI_PROVIDER: {provider_name}")


@lru_cache(maxsize=8)
def _create_openai_compatible_provider(
    api_key: str,
    model: str,
    base_url: str | None,
) -> OpenAICompatibleProvider:
    # Reuse the SDK's HTTP connection pool across task executions. Including
    # configuration in the cache key allows safe in-process config changes.
    return OpenAICompatibleProvider(
        api_key=api_key,
        model=model,
        base_url=base_url,
    )
