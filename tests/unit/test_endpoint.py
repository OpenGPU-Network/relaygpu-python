"""``endpoint``: ``models.get(name, endpoint=...)`` (``?endpoint=``, cached per endpoint) and ``run(..., endpoint=...)``
through the one submit path; ``output_text``. Details are mocked per the server contract (route-derived fields
describe the asked endpoint)."""

from __future__ import annotations

from typing import Any
from urllib.parse import parse_qsl, urlsplit

import httpx
import pytest

from relaygpu import ModelRetiredError, ValidationError, output_text
from tests.helpers import Mock, json_reply, maybe, relay_error

MODEL = "openai/gpt-5.5"
CHAT = {"method": "POST", "path": "/v2/openai/v1/chat/completions", "model_in_body": True, "async_default": False, "streams": True}
RESPONSES = {"method": "POST", "path": "/v2/openai/v1/responses", "model_in_body": True, "async_default": False, "streams": True}
RESPONSE = {
    "id": "resp_1",
    "object": "response",
    "model": MODEL,
    "status": "completed",
    "output": [
        {"type": "reasoning", "summary": []},
        {
            "type": "message",
            "role": "assistant",
            "content": [{"type": "output_text", "text": "Hello "}, {"type": "output_text", "text": "there."}],
        },
    ],
    "usage": {"input_tokens": 5, "output_tokens": 3},
    "task_id": "direct:r1",
    "mode": "direct",
}


def model_detail(route: dict[str, Any], **extra: Any) -> httpx.Response:
    body = {
        "name": MODEL,
        "status": "active",
        "endpoint": route,
        "endpoints": [{**CHAT, "name": "chat_completions"}, {**RESPONSES, "name": "responses"}],
        "request_schema": {"properties": {"input" if route is RESPONSES else "messages": {}}},
        **extra,
    }
    return json_reply(200, body)


def line(m: Mock, i: int) -> str:
    u = urlsplit(m.calls[i].url)
    return f"{m.calls[i].method} {u.path}{'?' + u.query if u.query else ''}"


class TestModelsGetEndpoint:
    async def test_sends_the_query_and_caches_per_endpoint(self, make: Any) -> None:
        m = Mock(model_detail(RESPONSES), model_detail(CHAT))
        relay = make(m)
        a = await maybe(relay.models.get(MODEL, endpoint="responses"))
        assert a["endpoint"]["path"] == "/v2/openai/v1/responses"
        assert (await maybe(relay.models.get(MODEL, endpoint="responses"))) is a
        b = await maybe(relay.models.get(MODEL))
        assert b["endpoint"]["path"] == "/v2/openai/v1/chat/completions"
        assert [line(m, i) for i in range(2)] == [f"GET /v2/models/{MODEL}?endpoint=responses", f"GET /v2/models/{MODEL}"]
        assert parse_qsl(urlsplit(m.calls[0].url).query) == [("endpoint", "responses")]

    async def test_an_endpoint_the_model_does_not_list_is_the_servers_typed_error_and_is_not_cached(self, make: Any) -> None:
        m = Mock(relay_error(422, "VALIDATION_ERROR"), relay_error(422, "VALIDATION_ERROR"))
        relay = make(m, retry=False)
        for _ in range(2):
            with pytest.raises(ValidationError) as ei:
                await maybe(relay.models.get(MODEL, endpoint="responses"))
            assert (ei.value.status, ei.value.code) == (422, "VALIDATION_ERROR")
        assert len(m.calls) == 2


class TestRunEndpoint:
    async def test_responses_goes_to_that_route_and_returns_the_body_as_sent(self, make: Any) -> None:
        m = Mock(model_detail(RESPONSES), json_reply(200, RESPONSE))
        out = await maybe(make(m).run(MODEL, {"input": "Say hello.", "model": "ignored"}, endpoint="responses", mode="direct"))
        assert out == RESPONSE
        assert output_text(out) == "Hello there."
        assert [line(m, i) for i in range(2)] == [f"GET /v2/models/{MODEL}?endpoint=responses", "POST /v2/openai/v1/responses"]
        assert m.calls[1].body == {"input": "Say hello.", "model": MODEL, "mode": "direct"}
        assert "idempotency-key" not in m.calls[1].headers  # a sync submit carries no key

    async def test_without_endpoint_the_requests_are_unchanged(self, make: Any) -> None:
        m = Mock(model_detail(CHAT), json_reply(200, {"choices": []}))
        await maybe(make(m).run(MODEL, {"messages": [{"role": "user", "content": "hi"}]}))
        assert [line(m, i) for i in range(2)] == [f"GET /v2/models/{MODEL}", "POST /v2/openai/v1/chat/completions"]
        assert m.calls[1].body == {"messages": [{"role": "user", "content": "hi"}], "model": MODEL}

    async def test_a_retired_model_is_refused_before_anything_is_sent(self, make: Any) -> None:
        m = Mock(model_detail(RESPONSES, status="retired"))
        with pytest.raises(ModelRetiredError):
            await maybe(make(m).run(MODEL, {"input": "x"}, endpoint="responses"))
        assert len(m.calls) == 1

    async def test_an_async_endpoint_route_takes_the_idempotency_key_and_the_202_path(self, make: Any) -> None:
        route = {**RESPONSES, "async_default": True}
        accepted = {"task_id": "direct:r2", "status": "queued", "poll_url": "/v2/tasks/direct:r2"}
        m = Mock(model_detail(route), json_reply(202, accepted))
        sub = await maybe(make(m).run(MODEL, {"input": "x"}, endpoint="responses", wait=False, idempotency_key="k-1"))
        assert sub["task_id"] == "direct:r2" and sub["replayed"] is False
        assert m.calls[1].headers["idempotency-key"] == "k-1"
        assert m.calls[1].body == {"input": "x", "model": MODEL, "async": True}

    async def test_a_refused_endpoint_surfaces_before_the_submit(self, make: Any) -> None:
        m = Mock(relay_error(422, "VALIDATION_ERROR"))
        with pytest.raises(ValidationError):
            await maybe(make(m, retry=False).run(MODEL, {"input": "x"}, endpoint="responses"))
        assert len(m.calls) == 1


class TestOutputText:
    def test_joins_the_output_text_parts_of_message_items_in_order(self) -> None:
        resp = {
            "output": [
                {"type": "message", "content": [{"type": "output_text", "text": "a"}, {"type": "refusal", "refusal": "no"}]},
                {"type": "function_call", "name": "f"},
                {"type": "message", "content": [{"type": "output_text", "text": "b"}]},
            ]
        }
        assert output_text(resp) == "ab"

    def test_empty_or_missing_output_is_the_empty_string(self) -> None:
        assert output_text({"output": []}) == ""
        assert output_text({}) == ""
        assert output_text({"output": [{"type": "message", "content": None}]}) == ""
