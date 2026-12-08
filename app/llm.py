import json


def rule_based_fallback(text, participants, now):
    return {"tasks": []}


def extract_tasks(text, participants, now, post, api_key):
    def fallback_result():
        result = rule_based_fallback(text, participants, now)
        result = dict(result)
        result["used_fallback"] = True
        return result

    if not api_key:
        return fallback_result()

    for _ in range(2):
        try:
            response = post(
                "https://chatkhu.example/v1/chat/completions",
                headers={"Authorization": f"Bearer {api_key}"},
                json={"text": text, "participants": participants},
                timeout=30,
            )
            result = json.loads(response)
            result["used_fallback"] = False
            return result
        except Exception:
            continue

    return fallback_result()
