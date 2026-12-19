"""HTTP-backed ``Policy``: an LLM planner for the bounded task loop.

Connects :mod:`istar_surf.task` (the ``Policy`` protocol, ``Step`` and plan
validation) with :mod:`istar_surf.models` (capability-tier routing): every
``plan`` or ``replan`` is exactly one OpenAI-compatible ``chat/completions``
request bounded by a timeout, with no internal retries - the
:class:`istar_surf.task.TaskRunner` owns recovery. The API key is read from the
environment, excluded from ``repr`` and scrubbed from every error message.
"""

from __future__ import annotations

import json
import math
import urllib.error
import urllib.request
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from typing import Any

from . import identity, models, task

MAX_ERROR = 300
MAX_HISTORY_ARGS = 120
REDACTED = "[REDACTED]"
_CHAT_SUFFIX = "/chat/completions"
_ENV_KEYS = {"endpoint": "ISTAR_SURF_MODEL_ENDPOINT", "model_id": "ISTAR_SURF_MODEL_ID"}


class PolicyError(Exception):
    """Configuration, transport, HTTP, parse or plan-validation failure."""


@dataclass(frozen=True)
class HttpPolicyConfig:
    """Connection settings for :class:`HttpPolicy`.

    ``endpoint`` is the API base and may already end in ``/v1`` (or in
    ``/chat/completions``); ``api_key`` is optional for local servers and is
    excluded from ``repr`` so it cannot leak through logs.
    """

    endpoint: str
    model_id: str
    api_key: str | None = field(default=None, repr=False)
    timeout_s: float = 30.0
    max_tokens: int = 1024
    temperature: float = 0.0

    def __post_init__(self) -> None:
        if not isinstance(self.endpoint, str) or not self.endpoint.strip():
            raise PolicyError("endpoint must be a non-empty string")
        endpoint = self.endpoint.strip()
        if not endpoint.lower().startswith(("http://", "https://")):
            raise PolicyError("endpoint must be an http(s) URL")
        object.__setattr__(self, "endpoint", endpoint)
        if not isinstance(self.model_id, str) or not self.model_id.strip():
            raise PolicyError("model_id must be a non-empty string")
        object.__setattr__(self, "model_id", self.model_id.strip())
        if self.api_key is not None:
            if not isinstance(self.api_key, str):
                raise PolicyError("api_key must be a string or None")
            if not self.api_key:
                object.__setattr__(self, "api_key", None)
        if (
            isinstance(self.timeout_s, bool)
            or not isinstance(self.timeout_s, (int, float))
            or not math.isfinite(self.timeout_s)
            or self.timeout_s <= 0
        ):
            raise PolicyError("timeout_s must be a positive finite number")
        object.__setattr__(self, "timeout_s", float(self.timeout_s))
        if (
            isinstance(self.max_tokens, bool)
            or not isinstance(self.max_tokens, int)
            or self.max_tokens <= 0
        ):
            raise PolicyError("max_tokens must be a positive integer")
        if (
            isinstance(self.temperature, bool)
            or not isinstance(self.temperature, (int, float))
            or not math.isfinite(self.temperature)
            or not 0.0 <= self.temperature <= 2.0
        ):
            raise PolicyError("temperature must be a finite number between 0 and 2")
        object.__setattr__(self, "temperature", float(self.temperature))

    @classmethod
    def from_env(cls, **overrides: Any) -> HttpPolicyConfig:
        """Build from ``ISTAR_SURF_*`` variables, with ``ISTAR_CONTROL_*`` fallbacks.

        ``MODEL_ENDPOINT`` and ``MODEL_ID`` are required, ``MODEL_API_KEY`` is
        optional. Keyword overrides win over the environment.
        """
        values: dict[str, Any] = {
            "endpoint": identity.env("MODEL_ENDPOINT"),
            "api_key": identity.env("MODEL_API_KEY"),
            "model_id": identity.env("MODEL_ID"),
        }
        values.update(overrides)
        missing = [_ENV_KEYS[name] for name in ("endpoint", "model_id") if not values.get(name)]
        if missing:
            raise PolicyError(f"missing model configuration: {', '.join(missing)}")
        return cls(**{key: value for key, value in values.items() if value is not None})


class HttpPolicy:
    """LLM-backed :class:`task.Policy` over an OpenAI-compatible endpoint.

    One HTTP request per call, bounded by ``config.timeout_s``; failures raise
    :class:`PolicyError` and are never retried here. ``known_tools`` restricts
    the plan both in the prompt and in :func:`task.validate_plan`.
    """

    _SYSTEM = (
        "You are the planner of a desktop automation agent. "
        "Reply with a single JSON object and nothing else."
    )

    def __init__(
        self,
        config: HttpPolicyConfig,
        *,
        known_tools: Iterable[str] = (),
        max_steps: int = task.DEFAULT_MAX_STEPS,
    ) -> None:
        if not isinstance(config, HttpPolicyConfig):
            raise TypeError("config must be an HttpPolicyConfig")
        if isinstance(known_tools, str):
            raise TypeError("known_tools must be an iterable of tool names, not a single string")
        tools = frozenset(known_tools)
        for tool in tools:
            if not isinstance(tool, str) or not tool.strip():
                raise ValueError("known_tools entries must be non-empty strings")
        if isinstance(max_steps, bool) or not isinstance(max_steps, int) or max_steps <= 0:
            raise ValueError("max_steps must be a positive integer")
        self._config = config
        self._known_tools = frozenset(tool.strip() for tool in tools)
        self._max_steps = max_steps

    @property
    def config(self) -> HttpPolicyConfig:
        """The connection settings (the API key is excluded from ``repr``)."""
        return self._config

    @classmethod
    def from_registry(
        cls, registry: models.ModelRegistry, kind: str = "analysis", **overrides: Any
    ) -> HttpPolicy:
        """Build a policy whose model id comes from tier routing.

        :func:`models.select_for_task` picks the model for ``kind``;
        ``overrides`` go to :meth:`HttpPolicyConfig.from_env`, and
        ``known_tools`` is forwarded to the constructor.
        """
        known_tools = overrides.pop("known_tools", ())
        spec = models.select_for_task(kind, registry)
        if spec is None:
            raise PolicyError(f"no model available for task kind {kind!r}")
        config = HttpPolicyConfig.from_env(model_id=spec.id, **overrides)
        return cls(config, known_tools=known_tools)

    # ---------------------------------------------------------------- planning

    def plan(self, goal: str) -> list[task.Step]:
        """Ask the model for an initial plan."""
        return self._ask(self._messages(self._validated_goal(goal)))

    def replan(
        self, goal: str, history: Sequence[task.StepResult], failed: task.StepResult
    ) -> list[task.Step]:
        """Ask the model for replacement steps, with the failure context."""
        goal = self._validated_goal(goal)
        return self._ask(self._messages(goal, extra=self._history_lines(history, failed)))

    @staticmethod
    def _validated_goal(goal: str) -> str:
        if not isinstance(goal, str) or not goal.strip():
            raise PolicyError("goal must be a non-empty string")
        return goal.strip()

    def _messages(self, goal: str, extra: Sequence[str] = ()) -> list[dict[str, str]]:
        tools = ", ".join(sorted(self._known_tools)) if self._known_tools else "(none listed)"
        lines = [
            f"Goal: {goal}",
            f"Available tools: {tools}",
            'Reply with JSON: {"steps": [{"tool": "<tool name>", "args": {...}, '
            '"expect": "<optional success substring>", "on_fail": "retry|replan|stop", '
            '"max_retries": <optional non-negative int>}]}',
            "Use only the available tools, give every step an args object, "
            "and do not repeat a step.",
            *extra,
        ]
        return [
            {"role": "system", "content": self._SYSTEM},
            {"role": "user", "content": "\n".join(lines)},
        ]

    def _history_lines(
        self, history: Sequence[task.StepResult], failed: task.StepResult
    ) -> list[str]:
        lines = ["Previous attempts:"]
        for item in history:
            outcome = "ok" if item.ok else f"failed: {self._short(item.error or 'unknown error')}"
            try:
                args = json.dumps(item.step.args, sort_keys=True, default=str)[:MAX_HISTORY_ARGS]
            except (TypeError, ValueError):
                args = "{...}"
            lines.append(f"- #{item.index} {item.step.tool} {args} -> {outcome}")
        lines.append(
            f"The step {failed.step.tool!r} failed; replace the plan instead of repeating it "
            "unchanged, and leave out steps that already succeeded."
        )
        return lines

    def _ask(self, messages: list[dict[str, str]]) -> list[task.Step]:
        return self._parse_steps(self._request(messages))

    # --------------------------------------------------------------- transport

    def _chat_url(self) -> str:
        base = self._config.endpoint.rstrip("/")
        return base if base.endswith(_CHAT_SUFFIX) else base + _CHAT_SUFFIX

    def _public_url(self) -> str:
        return self._chat_url().split("?", 1)[0].split("#", 1)[0]

    def _request(self, messages: list[dict[str, str]]) -> Any:
        payload = {
            "model": self._config.model_id,
            "messages": messages,
            "temperature": self._config.temperature,
            "max_tokens": self._config.max_tokens,
            "response_format": {"type": "json_object"},
        }
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        if self._config.api_key:
            headers["Authorization"] = f"Bearer {self._config.api_key}"
        request = urllib.request.Request(
            self._chat_url(),
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self._config.timeout_s) as response:
                raw = response.read()
        except urllib.error.HTTPError as error:
            raise PolicyError(
                f"HTTP {error.code} from {self._public_url()}: {self._body_snippet(error)}"
            ) from None
        except urllib.error.URLError as error:
            if isinstance(error.reason, TimeoutError):
                raise PolicyError(self._timeout_message()) from None
            raise PolicyError(
                f"cannot reach {self._public_url()}: {self._short(str(error.reason))}"
            ) from None
        except TimeoutError:
            raise PolicyError(self._timeout_message()) from None
        except (OSError, ValueError) as error:
            raise PolicyError(
                f"request to {self._public_url()} failed: {self._short(str(error))}"
            ) from None
        try:
            document = json.loads(raw)
        except ValueError:
            snippet = raw[:200].decode("utf-8", "replace") if isinstance(raw, bytes) else str(raw)
            raise PolicyError(f"endpoint reply is not JSON: {self._short(snippet)}") from None
        return self._content(document)

    def _content(self, document: Any) -> Any:
        if not isinstance(document, dict):
            raise PolicyError("endpoint reply is not a JSON object")
        choices = document.get("choices")
        if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
            raise PolicyError("endpoint reply has no choices")
        message = choices[0].get("message")
        if not isinstance(message, dict) or "content" not in message:
            raise PolicyError("endpoint reply has no message content")
        return message["content"]

    def _body_snippet(self, error: urllib.error.HTTPError) -> str:
        try:
            raw = error.read(512)
        except OSError:
            return self._short(str(error.reason))
        text = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else str(raw)
        return self._short(text) if text.strip() else self._short(str(error.reason))

    def _timeout_message(self) -> str:
        return f"request to {self._public_url()} timed out after {self._config.timeout_s:g}s"

    def _short(self, text: str) -> str:
        cleaned = self._redact(text)
        return cleaned if len(cleaned) <= MAX_ERROR else cleaned[:MAX_ERROR] + "..."

    def _redact(self, text: str) -> str:
        key = self._config.api_key
        if key:
            text = text.replace(key, REDACTED)
        return " ".join(str(text).split())

    # --------------------------------------------------------------- parsing

    def _parse_steps(self, content: Any) -> list[task.Step]:
        if not isinstance(content, str) or not content.strip():
            raise PolicyError("model reply has no message content")
        try:
            payload = json.loads(content)
        except ValueError:
            raise PolicyError(f"model reply is not valid JSON: {self._short(content)}") from None
        if not isinstance(payload, dict):
            raise PolicyError("model reply is not a JSON object")
        raw_steps = payload.get("steps")
        if not isinstance(raw_steps, list) or not raw_steps:
            raise PolicyError("model reply has no non-empty 'steps' list")
        steps = [self._to_step(index, entry) for index, entry in enumerate(raw_steps)]
        try:
            return task.validate_plan(
                steps, known_tools=self._known_tools or None, max_steps=self._max_steps
            )
        except task.PlanError as error:
            raise PolicyError(f"model plan rejected: {error}") from None

    def _to_step(self, index: int, entry: Any) -> task.Step:
        if not isinstance(entry, dict):
            raise PolicyError(f"step {index} is not a JSON object")
        tool = entry.get("tool")
        if not isinstance(tool, str) or not tool.strip():
            raise PolicyError(f"step {index} has no tool name")
        args = entry.get("args", {})
        if not isinstance(args, dict):
            raise PolicyError(f"step {index} ({tool}) args must be a JSON object")
        expect = entry.get("expect")
        if expect is not None and not isinstance(expect, (str, dict)):
            raise PolicyError(f"step {index} ({tool}) expect must be a string or an object")
        return task.Step(
            tool=tool,
            args=args,
            expect=expect,
            on_fail=entry.get("on_fail", "retry"),
            max_retries=entry.get("max_retries", 1),
        )
