"""LLM client with structured output via function calling.

Supports two providers:
- OpenRouter (default): DeepSeek V3 via OpenAI-compatible API. Very cheap.
- Anthropic (fallback): Direct Anthropic SDK. More expensive.

Provider is selected by DEFAULT_PROVIDER env var (defaults to "openrouter").
"""

import asyncio
import json
import logging
from typing import TypeVar

import anthropic
from openai import AsyncOpenAI
from pydantic import BaseModel

from src.config import (
    ANTHROPIC_API_KEY,
    ANTHROPIC_DEFAULT_MODEL,
    ANTHROPIC_ESCALATION_MODEL,
    ANTHROPIC_MAX_TOKENS,
    ANTHROPIC_TIMEOUT_SECONDS,
    ANTHROPIC_VERIFICATION_MODEL,
    DEFAULT_MODEL,
    DEFAULT_PROVIDER,
    ESCALATION_MODEL,
    OPENROUTER_API_KEY,
    OPENROUTER_BASE_URL,
    VERIFICATION_MODEL,
)
from src.models.errors import APIError

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


class ClaudeClient:
    """LLM client supporting OpenRouter (default) and Anthropic (fallback).

    Supports model escalation: pass a model parameter to any method
    to override the default. The default is DeepSeek V3 for cost efficiency.
    Use ESCALATION_MODEL for complex tasks.
    """

    def __init__(
        self,
        api_key: str | None = None,
        default_model: str | None = None,
        provider: str | None = None,
    ):
        self._provider = provider or DEFAULT_PROVIDER

        if self._provider == "openrouter":
            self._openrouter_key = api_key or OPENROUTER_API_KEY
            if not self._openrouter_key:
                raise ValueError(
                    "OPENROUTER_API_KEY not set. Provide via constructor or .env file."
                )
            self._default_model = default_model or DEFAULT_MODEL
            self._openai_client = AsyncOpenAI(
                base_url=OPENROUTER_BASE_URL,
                api_key=self._openrouter_key,
                timeout=ANTHROPIC_TIMEOUT_SECONDS,
            )
            self._anthropic_client = None
        elif self._provider == "anthropic":
            self._anthropic_key = api_key or ANTHROPIC_API_KEY
            if not self._anthropic_key:
                raise ValueError(
                    "ANTHROPIC_API_KEY not set. Provide via constructor or .env file."
                )
            self._default_model = default_model or ANTHROPIC_DEFAULT_MODEL
            self._anthropic_client = anthropic.AsyncAnthropic(
                api_key=self._anthropic_key,
                timeout=ANTHROPIC_TIMEOUT_SECONDS,
            )
            self._openai_client = None
        else:
            raise ValueError(f"Unknown provider: {self._provider}. Use 'openrouter' or 'anthropic'.")

    # ------------------------------------------------------------------
    # Model ID translation (OpenRouter <-> Anthropic)
    # ------------------------------------------------------------------

    # Maps OpenRouter model IDs to Anthropic direct model IDs
    _OPENROUTER_TO_ANTHROPIC: dict[str, str] = {
        "anthropic/claude-haiku-4-5": ANTHROPIC_DEFAULT_MODEL,
        "anthropic/claude-sonnet-4-6": ANTHROPIC_ESCALATION_MODEL,
    }

    def _resolve_model(self, model: str | None) -> str:
        """Resolve model ID for the current provider."""
        model = model or self._default_model
        if self._provider == "anthropic" and model in self._OPENROUTER_TO_ANTHROPIC:
            return self._OPENROUTER_TO_ANTHROPIC[model]
        return model

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    async def call_with_schema(
        self,
        prompt: str,
        output_schema: type[T],
        tool_name: str,
        model: str | None = None,
        system: str | None = None,
        max_tokens: int = ANTHROPIC_MAX_TOKENS,
    ) -> T:
        """Call LLM with function calling to get structured output.

        Args:
            prompt: The user message to send.
            output_schema: Pydantic model class defining expected output.
            tool_name: Name for the tool/function (e.g., "extract_quotes").
            model: Override model. Pass ESCALATION_MODEL for complex tasks.
            system: Optional system prompt.
            max_tokens: Maximum tokens in response.

        Returns:
            Parsed instance of output_schema.

        Raises:
            APIError: On API failure (timeout, rate limit, etc.)
        """
        model = self._resolve_model(model)

        if self._provider == "openrouter":
            return await self._openrouter_call_with_schema(
                prompt, output_schema, tool_name, model, system, max_tokens
            )
        else:
            return await self._anthropic_call_with_schema(
                prompt, output_schema, tool_name, model, system, max_tokens
            )

    async def call_text(
        self,
        prompt: str,
        model: str | None = None,
        system: str | None = None,
        max_tokens: int = ANTHROPIC_MAX_TOKENS,
    ) -> str:
        """Call LLM for plain text output.

        Args:
            prompt: The user message.
            model: Override model.
            system: Optional system prompt.
            max_tokens: Maximum tokens.

        Returns:
            The text response.
        """
        model = self._resolve_model(model)

        if self._provider == "openrouter":
            return await self._openrouter_call_text(prompt, model, system, max_tokens)
        else:
            return await self._anthropic_call_text(prompt, model, system, max_tokens)

    async def back_translate(
        self,
        text: str,
        source_lang: str,
        model: str | None = None,
    ) -> str:
        """Back-translate text to English for verification.

        Uses the cheaper verification model by default.

        Args:
            text: The translated text.
            source_lang: The language to translate from (e.g., "Spanish", "Mandarin").
            model: Override model (default: VERIFICATION_MODEL).

        Returns:
            English back-translation.
        """
        if model is None:
            model = (
                VERIFICATION_MODEL
                if self._provider == "openrouter"
                else ANTHROPIC_VERIFICATION_MODEL
            )

        prompt = (
            f"Translate the following {source_lang} text back into English. "
            f"Produce a literal, faithful translation — do not paraphrase or "
            f"embellish. Output ONLY the English translation, nothing else.\n\n"
            f"Text to translate:\n{text}"
        )

        return await self.call_text(prompt, model=model)

    # ------------------------------------------------------------------
    # OpenRouter (OpenAI-compatible) implementation
    # ------------------------------------------------------------------

    async def _openrouter_call_with_schema(
        self,
        prompt: str,
        output_schema: type[T],
        tool_name: str,
        model: str,
        system: str | None,
        max_tokens: int,
    ) -> T:
        """Structured output via OpenAI function calling format."""
        assert self._openai_client is not None

        tools = [
            {
                "type": "function",
                "function": {
                    "name": tool_name,
                    "description": f"Output structured data as {output_schema.__name__}",
                    "parameters": output_schema.model_json_schema(),
                },
            }
        ]

        messages: list[dict] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        try:
            response = await self._openai_client.chat.completions.create(
                model=model,
                max_tokens=max_tokens,
                messages=messages,
                tools=tools,
                tool_choice={"type": "function", "function": {"name": tool_name}},
            )
        except Exception as e:
            raise self._map_openai_error(e) from e

        # Extract function call arguments from response
        choice = response.choices[0]
        if choice.message.tool_calls:
            for tool_call in choice.message.tool_calls:
                if tool_call.function.name == tool_name:
                    args = json.loads(tool_call.function.arguments)
                    args = self._fix_openrouter_args(args)
                    try:
                        return output_schema.model_validate(args)
                    except Exception as e:
                        raise APIError(
                            service="openrouter",
                            status_code=None,
                            message=f"Schema validation failed: {e}",
                            retryable=True,
                        ) from e

        raise APIError(
            service="openrouter",
            status_code=None,
            message=f"No function call with name '{tool_name}' in response",
            retryable=True,
        )

    async def _openrouter_call_text(
        self,
        prompt: str,
        model: str,
        system: str | None,
        max_tokens: int,
    ) -> str:
        """Plain text output via OpenAI chat completions."""
        assert self._openai_client is not None

        messages: list[dict] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        try:
            response = await self._openai_client.chat.completions.create(
                model=model,
                max_tokens=max_tokens,
                messages=messages,
            )
        except Exception as e:
            raise self._map_openai_error(e) from e

        return response.choices[0].message.content or ""

    @staticmethod
    def _fix_openrouter_args(args: dict) -> dict:
        """Fix common OpenRouter response quirks.

        Handles:
        - Nested wrapping: {"parameter": {"quotes": [...]}} -> {"quotes": [...]}
        - JSON strings: {"quotes": "[...]"} -> {"quotes": [...]}
        """
        # Unwrap {"parameter": {...actual data...}}
        if "parameter" in args and isinstance(args["parameter"], dict):
            args = args["parameter"]

        # Unwrap JSON strings in values
        for key, val in args.items():
            if isinstance(val, str):
                val_stripped = val.strip()
                if val_stripped.startswith("[") or val_stripped.startswith("{"):
                    try:
                        args[key] = json.loads(val_stripped)
                    except json.JSONDecodeError:
                        pass

        return args

    @staticmethod
    def _map_openai_error(e: Exception) -> APIError:
        """Map OpenAI SDK exceptions to APIError."""
        from openai import APIStatusError, RateLimitError

        if isinstance(e, RateLimitError):
            return APIError(
                service="openrouter",
                status_code=429,
                message=str(e),
                retryable=True,
            )
        if isinstance(e, APIStatusError):
            retryable = e.status_code in (429, 502, 503, 529)
            return APIError(
                service="openrouter",
                status_code=e.status_code,
                message=str(e),
                retryable=retryable,
            )
        if isinstance(e, asyncio.TimeoutError):
            return APIError(
                service="openrouter",
                status_code=None,
                message="Request timed out",
                retryable=True,
            )
        return APIError(
            service="openrouter",
            status_code=None,
            message=str(e),
            retryable=False,
        )

    # ------------------------------------------------------------------
    # Anthropic direct implementation (fallback)
    # ------------------------------------------------------------------

    async def _anthropic_call_with_schema(
        self,
        prompt: str,
        output_schema: type[T],
        tool_name: str,
        model: str,
        system: str | None,
        max_tokens: int,
    ) -> T:
        """Structured output via Anthropic tool_use."""
        assert self._anthropic_client is not None

        tool_definition = {
            "name": tool_name,
            "description": f"Output structured data as {output_schema.__name__}",
            "input_schema": output_schema.model_json_schema(),
        }

        messages = [{"role": "user", "content": prompt}]

        try:
            response = await self._anthropic_client.messages.create(
                model=model,
                max_tokens=max_tokens,
                system=system or "",
                messages=messages,
                tools=[tool_definition],
                tool_choice={"type": "tool", "name": tool_name},
            )
        except anthropic.RateLimitError as e:
            raise APIError(
                service="claude",
                status_code=429,
                message=str(e),
                retryable=True,
            ) from e
        except anthropic.APIStatusError as e:
            retryable = e.status_code in (429, 529)
            raise APIError(
                service="claude",
                status_code=e.status_code,
                message=str(e),
                retryable=retryable,
            ) from e
        except asyncio.TimeoutError as e:
            raise APIError(
                service="claude",
                status_code=None,
                message="Request timed out",
                retryable=True,
            ) from e
        except anthropic.APIError as e:
            raise APIError(
                service="claude",
                status_code=None,
                message=str(e),
                retryable=False,
            ) from e

        # Extract tool_use block from response
        for block in response.content:
            if block.type == "tool_use" and block.name == tool_name:
                args = block.input
                # Fix same quirks as OpenRouter: string-wrapped JSON values
                args = self._fix_openrouter_args(args)
                try:
                    return output_schema.model_validate(args)
                except Exception as e:
                    raise APIError(
                        service="claude",
                        status_code=None,
                        message=f"Schema validation failed: {e}",
                        retryable=True,
                    ) from e

        raise APIError(
            service="claude",
            status_code=None,
            message=f"No tool_use block with name '{tool_name}' in response",
            retryable=True,
        )

    async def _anthropic_call_text(
        self,
        prompt: str,
        model: str,
        system: str | None,
        max_tokens: int,
    ) -> str:
        """Plain text output via Anthropic messages API."""
        assert self._anthropic_client is not None

        try:
            response = await self._anthropic_client.messages.create(
                model=model,
                max_tokens=max_tokens,
                system=system or "",
                messages=[{"role": "user", "content": prompt}],
            )
        except anthropic.RateLimitError as e:
            raise APIError(
                service="claude",
                status_code=429,
                message=str(e),
                retryable=True,
            ) from e
        except anthropic.APIStatusError as e:
            retryable = e.status_code in (429, 529)
            raise APIError(
                service="claude",
                status_code=e.status_code,
                message=str(e),
                retryable=retryable,
            ) from e
        except asyncio.TimeoutError as e:
            raise APIError(
                service="claude",
                status_code=None,
                message="Request timed out",
                retryable=True,
            ) from e

        # Extract text from response
        text_blocks = [b.text for b in response.content if b.type == "text"]
        return "\n".join(text_blocks)
