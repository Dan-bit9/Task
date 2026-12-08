from dataclasses import dataclass


@dataclass
class Task:
    title: str
    assignee: str
    due: str | None


def validate_task(raw, participants):
    title = raw.get("title")
    if not isinstance(title, str) or not title.strip():
        return None, "bad_title"

    assignee = raw.get("assignee")
    if assignee not in participants:
        assignee = "미지정"

    return Task(title=title, assignee=assignee, due=raw.get("due")), None
