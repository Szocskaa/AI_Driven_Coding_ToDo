"""S5: edit and delete todos and notes."""

import pytest

from entries.models import Entry

pytestmark = pytest.mark.django_db


def test_edit_page_shows_the_current_values(client):
    client.post("/", {"title": "Dentist", "body": "Bring card", "due_at": "2030-05-01T16:00"})
    todo = Entry.objects.get()

    html = client.get(f"/entries/{todo.pk}/edit/").content.decode()

    assert 'value="Dentist"' in html
    assert "Bring card" in html
    assert 'value="2030-05-01T16:00"' in html


def test_saving_updates_the_todo_and_keeps_it_done(client, user):
    todo = user.entries.create(title="old", done=True)

    response = client.post(
        f"/entries/{todo.pk}/edit/",
        {"title": "new", "body": "details", "due_at": "2030-05-01T16:00"},
        follow=True,
    )

    todo.refresh_from_db()
    assert (todo.title, todo.body, todo.done) == ("new", "details", True)
    assert todo.due_at is not None
    assert Entry.objects.count() == 1  # changed, not copied
    assert "Entry saved." in response.content.decode()


def test_due_date_can_be_removed(client):
    client.post("/", {"title": "Dentist", "due_at": "2030-05-01T16:00"})
    todo = Entry.objects.get()

    client.post(f"/entries/{todo.pk}/edit/", {"title": "Dentist", "due_at": ""})

    todo.refresh_from_db()
    assert todo.due_at is None


def test_edited_note_stays_a_note_without_due_date(client, user):
    note = user.entries.create(title="old", kind="note")
    url = f"/entries/{note.pk}/edit/"

    assert 'name="due_at"' not in client.get(url).content.decode()
    client.post(url, {"title": "new", "body": "text", "due_at": "2030-05-01T16:00"})

    note.refresh_from_db()
    assert (note.title, note.body, note.kind, note.due_at) == ("new", "text", "note", None)


def test_empty_title_is_not_saved(client, user):
    todo = user.entries.create(title="old")

    response = client.post(f"/entries/{todo.pk}/edit/", {"title": "  "})

    assert "Please type something to add." in response.content.decode()
    todo.refresh_from_db()
    assert todo.title == "old"


def test_edit_keeps_the_filter(client, user):
    todo = user.entries.create(title="a")
    url = f"/entries/{todo.pk}/edit/?status=open"

    assert url in client.get("/?status=open").content.decode()
    assert client.post(url, {"title": "b"}).url == "/?status=open"


def test_editing_a_missing_entry_gives_404(client):
    assert client.get("/entries/999/edit/").status_code == 404


@pytest.mark.parametrize("kind", ["todo", "note"])
def test_delete_asks_first_and_then_moves_only_that_entry_to_the_trash(client, kind, user):
    entry = user.entries.create(title="Old thing", kind=kind)
    user.entries.create(title="Keep me", kind=kind)
    url = f"/entries/{entry.pk}/delete/"

    html = client.get(url).content.decode()
    assert f"Delete this {kind}?" in html
    assert "Old thing" in html
    assert Entry.objects.active().count() == 2  # opening the page deletes nothing

    response = client.post(url, follow=True)
    assert "Entry moved to the trash." in response.content.decode()
    assert Entry.objects.active().get().title == "Keep me"


def test_delete_keeps_the_filter(client, user):
    todo = user.entries.create(title="a")
    url = f"/entries/{todo.pk}/delete/?status=open"

    assert url in client.get("/?status=open").content.decode()
    assert client.post(url).url == "/?status=open"


def test_deleting_a_missing_entry_gives_404(client):
    assert client.post("/entries/999/delete/").status_code == 404
