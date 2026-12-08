from datetime import datetime

import app.llm as llm


NOW = datetime(2026, 12, 8, 12, 0)


def test_extract_tasks_retries_once_when_response_is_not_json(monkeypatch):
    calls = []

    def fake_post(url, headers=None, json=None, timeout=None):
        calls.append((url, headers, json, timeout))
        return "not json"

    monkeypatch.setattr(
        llm,
        "rule_based_fallback",
        lambda text, participants, now: {"tasks": []},
    )

    result = llm.extract_tasks("회의 내용", [], NOW, fake_post, "configured-value")

    assert len(calls) == 2
    assert result["used_fallback"] is True


def test_extract_tasks_uses_fallback_after_two_non_json_responses(monkeypatch):
    def fake_post(url, headers=None, json=None, timeout=None):
        return "still not json"

    monkeypatch.setattr(
        llm,
        "rule_based_fallback",
        lambda text, participants, now: {"tasks": []},
    )

    result = llm.extract_tasks("회의 내용", [], NOW, fake_post, "configured-value")

    assert result["used_fallback"] is True


def test_extract_tasks_without_api_key_does_not_call_post(monkeypatch):
    calls = []

    def fake_post(url, headers=None, json=None, timeout=None):
        calls.append(True)
        return '{"tasks": []}'

    monkeypatch.setattr(
        llm,
        "rule_based_fallback",
        lambda text, participants, now: {"tasks": []},
    )

    result = llm.extract_tasks("회의 내용", [], NOW, fake_post, None)

    assert calls == []
    assert result["used_fallback"] is True


def test_extract_tasks_uses_fallback_when_post_raises(monkeypatch):
    def fake_post(url, headers=None, json=None, timeout=None):
        raise TimeoutError("request timed out")

    monkeypatch.setattr(
        llm,
        "rule_based_fallback",
        lambda text, participants, now: {"tasks": []},
    )

    result = llm.extract_tasks("회의 내용", [], NOW, fake_post, "configured-value")

    assert result["used_fallback"] is True


def test_extract_tasks_discards_invalid_tasks_and_counts_them():
    def fake_post(url, headers=None, json=None, timeout=None):
        return '{"tasks": [{"title": "", "assignee": "Alice", "due": "2026-12-11"}, {"title": "Valid", "assignee": "Alice", "due": null}]}'

    result = llm.extract_tasks("회의 내용", ["Alice"], NOW, fake_post, "configured-value")

    assert [task["title"] for task in result["tasks"]] == ["Valid"]
    assert result["stats"]["discarded"] == 1


def test_extract_tasks_discards_invalid_due_but_keeps_unknown_due():
    def fake_post(url, headers=None, json=None, timeout=None):
        return '{"tasks": [{"title": "Bad date", "assignee": "Alice", "due": "2026-13-45"}, {"title": "No date", "assignee": "Alice", "due": null}]}'

    result = llm.extract_tasks("회의 내용", ["Alice"], NOW, fake_post, "configured-value")

    assert [task["title"] for task in result["tasks"]] == ["No date"]
    assert result["tasks"][0]["due"] == "미정"
    assert result["stats"]["discarded"] == 1


def test_extract_tasks_records_llm_calls_failures_and_fallbacks():
    responses = iter(["not json", '{"tasks": []}'])

    def fake_post(url, headers=None, json=None, timeout=None):
        return next(responses)

    result = llm.extract_tasks("회의 내용", [], NOW, fake_post, "configured-value")

    assert result["stats"]["llm_calls"] == 2
    assert result["stats"]["llm_failures"] == 1
    assert result["stats"]["fallbacks"] == 0


def test_extract_tasks_replaces_assignee_not_in_participants():
    def fake_post(url, headers=None, json=None, timeout=None):
        return '{"tasks": [{"title": "Valid", "assignee": "Invented Person", "due": null}]}'

    result = llm.extract_tasks("Alice가 맡은 회의 내용", ["Alice"], NOW, fake_post, "configured-value")

    assert result["tasks"][0]["assignee"] == "미지정"
