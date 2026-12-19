"""Tests for the HTTP-backed policy against a local fake endpoint.

Every request goes to a ``http.server`` instance bound to 127.0.0.1 on an
ephemeral port; nothing here reaches the network.
"""

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from istar_surf import models, policy_http, task

SECRET = "sk-test-SUPERSECRET-1234567890"


def completion(content):
    """An OpenAI-compatible chat completion carrying *content*."""
    return {"choices": [{"index": 0, "message": {"role": "assistant", "content": content}}]}


class FakeEndpoint:
    """Local OpenAI-compatible endpoint: records requests, replies in-process.

    ``responder(record)`` receives ``{"path", "headers", "body"}`` and returns
    ``(status, payload)``.
    """

    def __init__(self, responder):
        self.responder = responder
        self.requests = []
        endpoint = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                length = int(self.headers.get("Content-Length") or 0)
                raw = self.rfile.read(length)
                record = {
                    "path": self.path,
                    "headers": dict(self.headers),
                    "body": json.loads(raw) if raw else None,
                }
                endpoint.requests.append(record)
                try:
                    status, payload = endpoint.responder(record)
                except Exception as error:  # a broken responder must not hang the test
                    status, payload = 500, {"error": str(error)}
                body = json.dumps(payload).encode("utf-8")
                try:
                    self.send_response(status)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                except OSError:
                    pass  # the client already gave up (timeout test)

            def log_message(self, *args):
                pass

        self._httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)

    @property
    def base_url(self):
        host, port = self._httpd.server_address[:2]
        return f"http://{host}:{port}"

    @property
    def url(self):
        return self.base_url + "/v1"

    def __enter__(self):
        self._thread.start()
        return self

    def __exit__(self, *exc):
        self._httpd.shutdown()
        self._httpd.server_close()


def config(server, *, api_key=None, timeout_s=5.0):
    return policy_http.HttpPolicyConfig(
        endpoint=server.url, model_id="test-model", api_key=api_key, timeout_s=timeout_s
    )


def steps_reply(*steps):
    return 200, completion(json.dumps({"steps": list(steps)}))


def test_plan_returns_valid_steps():
    with FakeEndpoint(
        lambda record: steps_reply(
            {"tool": "list_windows", "args": {}},
            {
                "tool": "desktop_click",
                "args": {"x": 10, "y": 20},
                "expect": "clicked",
                "on_fail": "stop",
                "max_retries": 0,
            },
        )
    ) as server:
        policy = policy_http.HttpPolicy(
            config(server), known_tools={"list_windows", "desktop_click"}
        )
        steps = policy.plan("click the button")

    assert [step.tool for step in steps] == ["list_windows", "desktop_click"]
    assert steps[1] == task.Step(
        "desktop_click", {"x": 10, "y": 20}, expect="clicked", on_fail="stop", max_retries=0
    )
    request = server.requests[0]
    assert request["path"] == "/v1/chat/completions"
    body = request["body"]
    assert body["model"] == "test-model"
    assert body["temperature"] == 0.0
    assert body["response_format"] == {"type": "json_object"}
    assert body["max_tokens"] == 1024
    prompt = json.dumps(body["messages"])
    assert "list_windows" in prompt
    assert "desktop_click" in prompt


def test_plan_without_v1_in_endpoint_still_appends_chat_path():
    with FakeEndpoint(lambda record: steps_reply({"tool": "probe", "args": {}})) as server:
        policy = policy_http.HttpPolicy(
            policy_http.HttpPolicyConfig(endpoint=server.base_url, model_id="m")
        )
        assert [step.tool for step in policy.plan("go")] == ["probe"]
    assert server.requests[0]["path"] == "/chat/completions"


def test_replan_sends_failure_context():
    with FakeEndpoint(
        lambda record: steps_reply({"tool": "focus_window", "args": {"hwnd": 3}})
    ) as server:
        policy = policy_http.HttpPolicy(config(server), known_tools={"click", "focus_window"})
        failed = task.StepResult(
            index=0,
            step=task.Step("click", {"x": 1}),
            ok=False,
            error="TimeoutError: no response",
            attempts=2,
        )
        steps = policy.replan("focus the window", (failed,), failed)

    assert [step.tool for step in steps] == ["focus_window"]
    payload = json.dumps(server.requests[0]["body"])
    assert "click" in payload
    assert "TimeoutError: no response" in payload
    assert "focus_window" in payload


def test_invalid_json_reply_raises():
    with FakeEndpoint(lambda record: (200, completion("not json at all"))) as server:
        with pytest.raises(policy_http.PolicyError, match="not valid JSON"):
            policy_http.HttpPolicy(config(server)).plan("do it")


def test_missing_choices_raises():
    with FakeEndpoint(lambda record: (200, {"result": "nope"})) as server:
        with pytest.raises(policy_http.PolicyError, match="no choices"):
            policy_http.HttpPolicy(config(server)).plan("do it")


def test_unknown_tool_in_plan_raises():
    with FakeEndpoint(lambda record: steps_reply({"tool": "rm_rf", "args": {}})) as server:
        policy = policy_http.HttpPolicy(config(server), known_tools={"safe_tool"})
        with pytest.raises(policy_http.PolicyError, match="unknown tool"):
            policy.plan("do it")


def test_http_500_raises_without_retry():
    with FakeEndpoint(lambda record: (500, {"error": "boom"})) as server:
        with pytest.raises(policy_http.PolicyError, match="HTTP 500"):
            policy_http.HttpPolicy(config(server)).plan("do it")
    assert len(server.requests) == 1


def test_timeout_raises():
    def responder(record):
        time.sleep(1.0)
        return steps_reply({"tool": "probe", "args": {}})

    with FakeEndpoint(responder) as server:
        policy = policy_http.HttpPolicy(config(server, timeout_s=0.2))
        started = time.monotonic()
        with pytest.raises(policy_http.PolicyError, match="timed out"):
            policy.plan("do it")
        elapsed = time.monotonic() - started
    assert elapsed < 0.9


def test_api_key_is_sent_but_never_in_errors():
    def responder(record):
        return 500, {"error": f"invalid key {SECRET}"}

    with FakeEndpoint(responder) as server:
        policy = policy_http.HttpPolicy(config(server, api_key=SECRET))
        with pytest.raises(policy_http.PolicyError) as caught:
            policy.plan("do it")

    assert server.requests[0]["headers"]["Authorization"] == f"Bearer {SECRET}"
    message = str(caught.value)
    assert SECRET not in message
    assert policy_http.REDACTED in message
    assert SECRET not in repr(policy.config)


def test_from_env_prefers_surf_and_falls_back_to_control(monkeypatch):
    for name in (
        "ISTAR_SURF_MODEL_ENDPOINT",
        "ISTAR_SURF_MODEL_ID",
        "ISTAR_SURF_MODEL_API_KEY",
    ):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("ISTAR_CONTROL_MODEL_ENDPOINT", "http://127.0.0.1:9/v1")
    monkeypatch.setenv("ISTAR_CONTROL_MODEL_ID", "legacy-model")
    monkeypatch.delenv("ISTAR_CONTROL_MODEL_API_KEY", raising=False)

    config_from_env = policy_http.HttpPolicyConfig.from_env()
    assert config_from_env.endpoint == "http://127.0.0.1:9/v1"
    assert config_from_env.model_id == "legacy-model"
    assert config_from_env.api_key is None

    monkeypatch.setenv("ISTAR_SURF_MODEL_ENDPOINT", "http://127.0.0.1:8/v1")
    monkeypatch.setenv("ISTAR_SURF_MODEL_ID", "new-model")
    assert policy_http.HttpPolicyConfig.from_env().endpoint == "http://127.0.0.1:8/v1"
    assert policy_http.HttpPolicyConfig.from_env().model_id == "new-model"


def test_from_env_without_endpoint_raises(monkeypatch):
    monkeypatch.delenv("ISTAR_SURF_MODEL_ENDPOINT", raising=False)
    monkeypatch.delenv("ISTAR_CONTROL_MODEL_ENDPOINT", raising=False)
    with pytest.raises(policy_http.PolicyError, match="ISTAR_SURF_MODEL_ENDPOINT"):
        policy_http.HttpPolicyConfig.from_env(model_id="m")


def test_from_registry_picks_the_tier_model(monkeypatch):
    monkeypatch.setenv("ISTAR_SURF_MODEL_ENDPOINT", "http://127.0.0.1:9/v1")
    monkeypatch.delenv("ISTAR_CONTROL_MODEL_ENDPOINT", raising=False)
    registry = models.ModelRegistry.from_dict(
        {
            "models": [
                {"id": "fast-model", "tier": "fast", "location": "remote", "context_limit": 1000},
                {
                    "id": "reasoner",
                    "tier": "reasoning",
                    "location": "remote",
                    "context_limit": 1000,
                },
            ]
        }
    )
    analysis = policy_http.HttpPolicy.from_registry(registry, kind="analysis")
    assert analysis.config.model_id == "reasoner"
    assert analysis.config.endpoint == "http://127.0.0.1:9/v1"
    mechanical = policy_http.HttpPolicy.from_registry(registry, kind="mechanical")
    assert mechanical.config.model_id == "fast-model"


def test_from_registry_empty_registry_raises():
    with pytest.raises(policy_http.PolicyError, match="no model available"):
        policy_http.HttpPolicy.from_registry(models.ModelRegistry())


def test_config_rejects_bad_values():
    with pytest.raises(policy_http.PolicyError):
        policy_http.HttpPolicyConfig(endpoint="ftp://x", model_id="m")
    with pytest.raises(policy_http.PolicyError):
        policy_http.HttpPolicyConfig(endpoint="http://x", model_id=" ")
    with pytest.raises(policy_http.PolicyError):
        policy_http.HttpPolicyConfig(endpoint="http://x", model_id="m", timeout_s=0)
    with pytest.raises(policy_http.PolicyError):
        policy_http.HttpPolicyConfig(endpoint="http://x", model_id="m", max_tokens=0)
    with pytest.raises(policy_http.PolicyError):
        policy_http.HttpPolicyConfig(endpoint="http://x", model_id="m", temperature=3)
