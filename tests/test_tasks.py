import pytest

from app.tasks import validate_task


@pytest.mark.parametrize("title", [None, 123, "", "   "])
def test_validate_task_rejects_missing_or_non_string_title(title):
    task, reason = validate_task(
        {"title": title, "assignee": "Alice", "due": "2026-12-11"},
        ["Alice"],
    )

    assert task is None
    assert reason == "bad_title"


def test_validate_task_replaces_unknown_assignee_with_undesignated():
    task, reason = validate_task(
        {"title": "Prepare slides", "assignee": "Unknown", "due": None},
        ["Alice"],
    )

    assert task.title == "Prepare slides"
    assert task.assignee == "미지정"
    assert task.due is None
    assert reason is None


def test_validate_task_keeps_valid_assignee_and_due():
    task, reason = validate_task(
        {"title": "Review notes", "assignee": "Alice", "due": "2026-12-11"},
        ["Alice"],
    )

    assert task.title == "Review notes"
    assert task.assignee == "Alice"
    assert task.due == "2026-12-11"
    assert reason is None
