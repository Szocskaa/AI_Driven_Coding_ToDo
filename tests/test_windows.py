"""S2 and S8: todos, assistant and notes live in separate windows."""

import pytest

from entries.models import Entry

pytestmark = pytest.mark.django_db


def split_windows(html):
    """Return the HTML of the todos window and of the notes window."""
    before_notes, notes = html.split('id="notes-window"')
    before_assistant, _ = before_notes.split('id="assistant-window"')
    return before_assistant.split('id="todos-window"')[1], notes


def get_assistant(html):
    """Return the HTML of the assistant window."""
    return html.split('id="assistant-window"')[1].split('id="notes-window"')[0]


def test_each_window_shows_only_its_own_entries(client, user):
    user.entries.create(title="Buy milk")
    user.entries.create(title="Gift ideas", body="book\nscarf", kind="note")

    todos, notes = split_windows(client.get("/").content.decode())

    assert "Buy milk" in todos and "Buy milk" not in notes
    assert "Gift ideas" in notes and "Gift ideas" not in todos
    assert "book<br>scarf" in notes  # line breaks are kept


def test_each_window_has_a_form_for_its_own_kind(client):
    todos, notes = split_windows(client.get("/").content.decode())

    assert 'name="kind" value="todo"' in todos
    assert 'name="kind" value="note"' in notes
    assert 'type="radio"' not in todos + notes


@pytest.mark.parametrize("kind", ["todo", "note"])
def test_error_is_shown_in_the_window_that_was_used(client, kind):
    response = client.post("/", {"kind": kind, "title": "", "body": "keep this text"})

    todos, notes = split_windows(response.content.decode())
    used, other = (todos, notes) if kind == "todo" else (notes, todos)

    assert "Please type something to add." in used
    assert "keep this text" in used  # nothing the user typed is lost
    assert "Please type something to add." not in other
    assert "keep this text" not in other
    assert Entry.objects.count() == 0


def test_taskbar_shows_progress(client, user):
    user.entries.create(title="a", done=True)
    user.entries.create(title="b")

    assert "1/2 done" in client.get("/").content.decode()


def test_smart_add_is_in_the_assistant_window(client, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

    html = client.get("/").content.decode()

    assert "Smart add" in get_assistant(html)
    assert "Smart add" not in split_windows(html)[0]
    assert "Tell me what you need to do" in html


def test_assistant_sleeps_without_api_key(client, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    assistant = get_assistant(client.get("/").content.decode())

    assert "asleep" in assistant
    assert "<form" not in assistant  # nothing that could fail


def test_desktop_icons_are_shown(client):
    html = client.get("/").content.decode()

    for name in ["backlog", "calendar"]:
        assert f"</div>{name}</div>" in html  # only decoration
    for name in ["archive", "settings", "trash"]:
        assert f'<a class="icon" href="/{name}/"' in html
