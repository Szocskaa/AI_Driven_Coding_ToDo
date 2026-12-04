"""S4: filter the todos by All / Open / Done."""

import pytest

from entries.models import Entry

pytestmark = pytest.mark.django_db


@pytest.fixture
def entries(user):
    user.entries.create(title="open todo")
    user.entries.create(title="done todo", done=True)
    user.entries.create(title="a note", kind="note")


@pytest.mark.parametrize(
    "url, titles, active",
    [
        ("/", ["done todo", "open todo"], "All"),
        ("/?status=all", ["done todo", "open todo"], "All"),
        ("/?status=open", ["open todo"], "Open"),
        ("/?status=done", ["done todo"], "Done"),
        ("/?status=nonsense", ["done todo", "open todo"], "All"),
    ],
)
def test_filter_shows_the_right_todos(client, entries, url, titles, active):
    response = client.get(url)
    html = response.content.decode()

    assert [todo.title for todo in response.context["todos"]] == titles
    assert f'aria-current="true">{active}</a>' in html
    assert html.count("aria-current") == 1


@pytest.mark.parametrize("status", ["open", "done"])
def test_filter_changes_neither_progress_nor_notes(client, entries, status):
    html = client.get(f"/?status={status}").content.decode()

    assert "1 of 2 done" in html
    assert "a note.txt" in html


def test_filter_is_kept_after_marking_a_todo(client, entries):
    todo = Entry.objects.get(title="open todo")
    toggle_url = f"/entries/{todo.pk}/toggle/?status=open"

    assert toggle_url in client.get("/?status=open").content.decode()
    assert client.post(toggle_url).url == "/?status=open"


@pytest.mark.parametrize("kind", ["todo", "note"])
def test_filter_is_kept_after_adding(client, kind):
    response = client.post("/?status=open", {"kind": kind, "title": "new"})

    assert response.url == "/?status=open"


def test_empty_filter_has_its_own_message(client, user):
    todo = user.entries.create(title="only one")
    assert "No done todos yet." in client.get("/?status=done").content.decode()

    todo.done = True
    todo.save()
    assert "No open todos." in client.get("/?status=open").content.decode()
