"""S6: notes vs todos, optional due dates, overdue highlighting."""

from datetime import timedelta

import pytest
from django.utils import timezone

from entries.models import Entry

pytestmark = pytest.mark.django_db


def test_new_entries_default_to_todo(user):
    assert user.entries.create(title="old style entry").kind == Entry.Kind.TODO


def test_add_note_with_body(client):
    client.post("/", {"kind": "note", "title": "Gift ideas", "body": "book\nscarf"})

    note = Entry.objects.get()
    assert note.kind == Entry.Kind.NOTE
    assert note.body == "book\nscarf"


def test_add_todo_with_due_date(client):
    client.post("/", {"kind": "todo", "title": "Dentist", "due_at": "2030-05-01T16:00"})

    todo = Entry.objects.get()
    local_due = timezone.localtime(todo.due_at)
    assert (local_due.year, local_due.month, local_due.day, local_due.hour) == (2030, 5, 1, 16)


def test_due_date_is_optional(client):
    client.post("/", {"kind": "todo", "title": "Someday"})

    assert Entry.objects.get().due_at is None


def test_note_ignores_due_date(client):
    client.post("/", {"kind": "note", "title": "Idea", "due_at": "2030-05-01T16:00"})

    assert Entry.objects.get().due_at is None


def test_invalid_due_date_shows_error(client):
    response = client.post("/", {"kind": "todo", "title": "X", "due_at": "not a date"})

    assert response.status_code == 200
    assert Entry.objects.count() == 0


def test_overdue_rule():
    past = timezone.now() - timedelta(hours=1)
    future = timezone.now() + timedelta(hours=1)

    assert Entry(kind="todo", title="a", due_at=past).is_overdue
    assert not Entry(kind="todo", title="b", due_at=future).is_overdue
    assert not Entry(kind="todo", title="c", due_at=past, done=True).is_overdue
    assert not Entry(kind="note", title="d", due_at=past).is_overdue
    assert not Entry(kind="todo", title="e").is_overdue


def test_overdue_todo_is_highlighted_in_list(client, user):
    user.entries.create(title="Late", due_at=timezone.now() - timedelta(days=1))

    html = client.get("/").content.decode()

    assert "entry--overdue" in html
    assert "OVERDUE" in html


def test_due_label_shows_the_year_only_if_it_is_not_this_year():
    now = timezone.localtime()
    this_year = now.replace(month=12, day=5, hour=16, minute=0)
    later = this_year.replace(year=now.year + 1)

    # done=True, so the label never says OVERDUE, whatever day the test runs
    assert Entry(title="a", done=True, due_at=this_year).due_label == "DUE 5 DEC · 16:00"
    assert Entry(title="b", done=True, due_at=later).due_label == f"DUE 5 DEC {now.year + 1} · 16:00"


def test_note_and_todo_are_marked_by_kind_in_list(client, user):
    user.entries.create(title="A note", kind="note")
    user.entries.create(title="A todo", kind="todo")

    html = client.get("/").content.decode()

    assert "entry--note" in html
    assert "entry--todo" in html
