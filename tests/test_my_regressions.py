"""Lab 8 Part E: turn YOUR Week-7 failures into regression tests.

Write at least three tests. Each one must:
  - have a name that says what went wrong, e.g. test_empty_sources_does_not_crash_ui
  - FAIL on the old code (check by temporarily undoing your fix), and PASS after the fix.
Use the fixtures `service`, `settings` from conftest.py, or build a TestClient like tests/test_security.py.
"""
import pytest

from assistant_core.models import Intent, Message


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


# def test_<your_bug_2>(...):
# def test_<your_bug_3>(...):
