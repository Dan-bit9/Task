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
