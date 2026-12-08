import json
from datetime import datetime

from app.tasks import validate_task


def rule_based_fallback(text, participants, now):
    return {"tasks": []}


def extract_tasks(text, participants, now, post, api_key):
    stats = {
        "discarded": 0,
        "llm_calls": 0,
        "llm_failures": 0,
        "fallbacks": 0,
    }

    def fallback_result():
        stats["fallbacks"] += 1
        result = rule_based_fallback(text, participants, now)
        result = dict(result)
        result["used_fallback"] = True
        result["stats"] = dict(stats)
        return result

    if not api_key:
        return fallback_result()

    for _ in range(2):
        try:
            stats["llm_calls"] += 1
            response = post(
                "https://chatkhu.example/v1/chat/completions",
                headers={"Authorization": f"Bearer {api_key}"},
                json={"text": text, "participants": participants},
                timeout=30,
            )
            result = json.loads(response)
        except Exception:
            stats["llm_failures"] += 1
            continue

        valid_tasks = []
        for raw_task in result.get("tasks", []):
            task, reason = validate_task(raw_task, participants)
            if task is None:
                stats["discarded"] += 1
                continue

            if task.due is None:
                due = "미정"
            else:
                try:
                    datetime.strptime(task.due, "%Y-%m-%d")
                except (TypeError, ValueError):
                    stats["discarded"] += 1
                    continue
                due = task.due

            valid_tasks.append(
                {"title": task.title, "assignee": task.assignee, "due": due}
            )

        return {
            "tasks": valid_tasks,
            "used_fallback": False,
            "stats": dict(stats),
        }

    return fallback_result()
