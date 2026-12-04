"""S11: calendar.exe lists the open todos with a due date, day by day."""

from datetime import datetime, timedelta

import pytest
from django.utils import timezone

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def fixed_now(monkeypatch):
    """In these tests it is always Friday 4 December 2026, 12:00."""
    now = timezone.make_aware(datetime(2026, 12, 4, 12, 0))
    monkeypatch.setattr(timezone, "now", lambda: now)


def at(*date_and_time):
    """A due date in local time, e.g. at(2026, 12, 4, 18, 0)."""
    return timezone.make_aware(datetime(*date_and_time))


def get_days(client):
    """Return what the calendar shows: a list of (heading, titles)."""
    days = []
    for todo in client.get("/calendar/").context["todos"]:
        if not days or days[-1][0] != todo.day_title:
            days.append((todo.day_title, []))
        days[-1][1].append(todo.title)
    return days


def test_todos_are_grouped_by_day_and_sorted_by_time(client, user):
    user.entries.create(title="next year", due_at=at(2027, 1, 5, 18, 0))
    user.entries.create(title="late today", due_at=at(2026, 12, 4, 23, 59))
    user.entries.create(title="tomorrow", due_at=at(2026, 12, 5, 0, 0))
    user.entries.create(title="soon today", due_at=at(2026, 12, 4, 13, 0))
    user.entries.create(title="monday", due_at=at(2026, 12, 7, 10, 0))

    assert get_days(client) == [
        ("TODAY · Fri 4 Dec", ["soon today", "late today"]),
        ("TOMORROW · Sat 5 Dec", ["tomorrow"]),
        ("Mon 7 Dec", ["monday"]),
        ("Tue 5 Jan 2027", ["next year"]),
    ]


def test_overdue_todos_are_together_at_the_top(client, user):
    user.entries.create(title="tonight", due_at=at(2026, 12, 4, 18, 0))
    user.entries.create(title="this morning", due_at=at(2026, 12, 4, 9, 0))
    user.entries.create(title="homework", due_at=at(2026, 11, 30, 16, 0))

    assert get_days(client) == [
        ("OVERDUE", ["homework", "this morning"]),
        ("TODAY · Fri 4 Dec", ["tonight"]),
    ]
    html = client.get("/calendar/").content.decode()
    assert "30 Nov 16:00" in html
    assert html.count("agenda__day--overdue") == 1


def test_only_open_todos_with_a_due_date_are_shown(client, user):
    due = at(2026, 12, 5, 16, 0)
    user.entries.create(title="no date")
    user.entries.create(title="done", due_at=due, done=True)
    user.entries.create(title="deleted", due_at=due, deleted_at=timezone.now())
    user.entries.create(title="note", kind="note")

    assert "No open todos with a due date." in client.get("/calendar/").content.decode()


def test_a_todo_links_to_its_edit_page(client, user):
    todo = user.entries.create(title="Dentist", due_at=timezone.now() + timedelta(hours=1))

    html = client.get("/calendar/").content.decode()

    assert f'href="/entries/{todo.pk}/edit/">Dentist</a>' in html
    assert "13:00" in html


def test_the_calendar_is_private(client, django_user_model):
    other = django_user_model.objects.create_user("aron")
    other.entries.create(title="secret plan", due_at=at(2026, 12, 5, 16, 0))

    assert "secret plan" not in client.get("/calendar/").content.decode()
