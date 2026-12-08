from datetime import date, timedelta


def month_grid(year, month, week_start="sun"):
    first_day = date(year, month, 1)
    sunday_offset = (first_day.weekday() + 1) % 7
    start = first_day - timedelta(days=sunday_offset)

    return [
        {
            "date": start + timedelta(days=index),
            "in_month": (start + timedelta(days=index)).month == month,
        }
        for index in range(42)
    ]


def place_tasks(grid, tasks):
    placed_grid = [dict(cell, tasks=[], overload=False) for cell in grid]
    undated = []

    for task in tasks:
        if task.get("due") is None:
            undated.append(task)
            continue

        due = date.fromisoformat(task["due"])
        for cell in placed_grid:
            if cell["date"] == due:
                cell["tasks"].append(task)
                cell["overload"] = len(cell["tasks"]) >= 3
                break

    return {"grid": placed_grid, "undated": undated}
