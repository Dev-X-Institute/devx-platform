from __future__ import annotations

from openai import AsyncOpenAI

from devx_ai_worker.contracts import ProviderRequest


class OpenAICompatibleProvider:
    """Chat completions adapter for OpenAI and compatible HTTP APIs."""

    def __init__(
        self,
        *,
        api_key: str,
        model: str,
        base_url: str | None = None,
        client: AsyncOpenAI | None = None,
    ) -> None:
        if not api_key.strip():
            raise ValueError("OPENAI_API_KEY must be configured")
        if not model.strip():
            raise ValueError("AI_MODEL must be configured")
        self._model = model
        self._client = client or AsyncOpenAI(
            api_key=api_key,
            base_url=base_url or None,
        )

    async def complete(self, request: ProviderRequest) -> str:
        response = await self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": request.system_prompt},
                {"role": "user", "content": request.user_prompt},
            ],
        )
        if not response.choices:
            raise RuntimeError("OpenAI-compatible provider returned no choices")
        content = response.choices[0].message.content
        if not isinstance(content, str) or not content.strip():
            raise RuntimeError("OpenAI-compatible provider returned no text content")
        return content
