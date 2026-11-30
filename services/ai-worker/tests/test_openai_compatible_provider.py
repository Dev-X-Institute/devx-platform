from __future__ import annotations

import unittest
from types import SimpleNamespace
from typing import Any
from unittest.mock import patch

from devx_ai_worker.contracts import ProviderRequest
from devx_ai_worker.providers.factory import create_provider
from devx_ai_worker.providers.openai_compatible import OpenAICompatibleProvider


class FakeChatCompletions:
    def __init__(self, content: str | None) -> None:
        self.content = content
        self.calls: list[dict[str, Any]] = []

    async def create(self, **kwargs: Any) -> SimpleNamespace:
        self.calls.append(kwargs)
        message = SimpleNamespace(content=self.content)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


class FakeOpenAIClient:
    def __init__(self, content: str | None) -> None:
        self.chat = SimpleNamespace(
            completions=FakeChatCompletions(content),
        )


def make_request() -> ProviderRequest:
    return ProviderRequest(
        app_id="education-web",
        feature_key="lesson.explain",
        system_prompt="Use the lesson only.",
        user_prompt="Lesson: ...\nQuestion: Why?",
        context={"question": "Why?"},
    )


class OpenAICompatibleProviderTests(unittest.IsolatedAsyncioTestCase):
    async def test_sends_chat_messages_and_returns_text(self) -> None:
        client = FakeOpenAIClient("A force is a push or pull.")
        provider = OpenAICompatibleProvider(
            api_key="test-key",
            model="test-model",
            base_url="https://api.example.test/v1",
            client=client,  # type: ignore[arg-type]
        )

        result = await provider.complete(make_request())

        self.assertEqual(result, "A force is a push or pull.")
        call = client.chat.completions.calls[0]
        self.assertEqual(call["model"], "test-model")
        self.assertEqual(
            call["messages"],
            [
                {"role": "system", "content": "Use the lesson only."},
                {"role": "user", "content": "Lesson: ...\nQuestion: Why?"},
            ],
        )

    async def test_rejects_response_without_text(self) -> None:
        provider = OpenAICompatibleProvider(
            api_key="test-key",
            model="test-model",
            client=FakeOpenAIClient("  "),  # type: ignore[arg-type]
        )

        with self.assertRaisesRegex(RuntimeError, "no text content"):
            await provider.complete(make_request())

    def test_factory_selects_openai_compatible_adapter_from_environment(self) -> None:
        with patch.dict(
            "os.environ",
            {
                "AI_PROVIDER": "openai_compatible",
                "OPENAI_API_KEY": "test-key",
                "AI_MODEL": "test-model",
                "OPENAI_BASE_URL": "https://api.example.test/v1",
            },
        ):
            provider = create_provider()

        self.assertIsInstance(provider, OpenAICompatibleProvider)


if __name__ == "__main__":
    unittest.main()
