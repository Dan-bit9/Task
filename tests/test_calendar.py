from datetime import date

from app.calendar import month_grid, place_tasks


def test_month_grid_december_has_42_cells_and_crosses_year_boundary():
    grid = month_grid(2026, 12)

    assert len(grid) == 42
    assert grid[0] == {"date": date(2026, 11, 29), "in_month": False}
    assert grid[-1] == {"date": date(2027, 1, 9), "in_month": False}


def test_month_grid_marks_february_29_as_in_month_in_leap_year():
    grid = month_grid(2024, 2)

    february_29 = next(cell for cell in grid if cell["date"] == date(2024, 2, 29))
    assert february_29["in_month"] is True


def test_place_tasks_adds_dated_tasks_and_marks_overload():
    grid = month_grid(2026, 12)
    tasks = [
        {"title": "Task 1", "due": "2026-12-10"},
        {"title": "Task 2", "due": "2026-12-10"},
        {"title": "Task 3", "due": "2026-12-10"},
    ]

    result = place_tasks(grid, tasks)

    cell = next(cell for cell in result["grid"] if cell["date"] == date(2026, 12, 10))
    assert cell["tasks"] == tasks
    assert cell["overload"] is True
    assert result["undated"] == []


def test_place_tasks_returns_undated_tasks_separately():
    grid = month_grid(2026, 12)
    task = {"title": "No due date", "due": None}

    result = place_tasks(grid, [task])

    assert result["undated"] == [task]
    assert all(task not in cell.get("tasks", []) for cell in result["grid"])
