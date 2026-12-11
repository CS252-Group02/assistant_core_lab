"""Lab 8 Part E: turn YOUR Week-7 failures into regression tests.

Write at least three tests. Each one must:
  - have a name that says what went wrong, e.g. test_empty_sources_does_not_crash_ui
  - FAIL on the old code (check by temporarily undoing your fix), and PASS after the fix.
Use the fixtures `service`, `settings` from conftest.py, or build a TestClient like tests/test_security.py.
"""
import httpx
from assistant_core.models import Message
from ui.api_client import AssistantClient


def test_example_greeting_still_works(service):
    """Example: a control case that must never break."""
    assert "Hello" in service.handle(Message(text="hi")).answer


def test_lab7_chat_sends_message_and_session_id():
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json={"answer": "Hello", "intent": "greeting", "request_id": "r1"})

    result = AssistantClient(transport=httpx.MockTransport(handler)).ask("hi", "session-6")
    assert result.ok
    assert requests[0].method == "POST"
    assert requests[0].url.path == "/v1/chat"
    assert requests[0].read() == b'{"message":"hi","session_id":"session-6"}'


def test_lab7_chat_preserves_source_and_status_fields():
    body = {
        "answer": "See the handbook.", "intent": "rule", "request_id": "r2",
        "sources": [{"id": "H26#5.3", "title": "Thesis registration"}],
        "path": "retrieval", "escalate": True, "degraded": False,
    }
    client = AssistantClient(transport=httpx.MockTransport(lambda request: httpx.Response(200, json=body)))
    result = client.ask("thesis rules", "s2")
    assert result.sources == body["sources"]
    assert result.path == "retrieval" and result.escalate and not result.degraded


def test_lab7_health_check_returns_false_when_backend_fails():
    client = AssistantClient(transport=httpx.MockTransport(lambda request: httpx.Response(503)))
    assert client.healthy() is False
