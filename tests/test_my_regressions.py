"""Lab 8 Part E regression tests for Week 7 usability findings and BUG-7."""

import httpx
import pytest

from assistant_core.models import Intent, Message
from ui.api_client import AssistantClient


def test_example_greeting_still_works(service):
    """Example: a control case that must never break."""
    assert "Hello" in service.handle(Message(text="hi")).answer


@pytest.mark.parametrize(
    ("question", "amount"),
    [
        ("tuition for 18 credits and two retakes", "9,450,000"),
        ("tuition for ONE retake and 18 credits", "8,775,000"),
        ("tuition for 18 credits and ten retakes", "14,850,000"),
    ],
)
def test_retake_number_as_word(service, question, amount):
    """BUG-7: Spelled-out retake counts must contribute to the quoted tuition."""
    response = service.handle(Message(text=question))
    assert response.intent is Intent.FEE
    assert response.answer == f"Your tuition is {amount} VND."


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
