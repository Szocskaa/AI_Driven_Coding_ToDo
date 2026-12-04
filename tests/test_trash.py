"""S9: deleted entries go to the trash first."""

from datetime import timedelta

import pytest
from django.utils import timezone

from entries.models import Entry

pytestmark = pytest.mark.django_db


def create_deleted(user, days_ago=0, **fields):
    """Create an entry that was moved to the trash some days ago."""
    return user.entries.create(deleted_at=timezone.now() - timedelta(days=days_ago), **fields)


# ---------- Delete ----------


@pytest.mark.parametrize("kind", ["todo", "note"])
def test_deleting_moves_the_entry_to_the_trash(client, user, kind):
    entry = user.entries.create(title="Old thing", kind=kind)

    client.post(f"/entries/{entry.pk}/delete/")

    entry.refresh_from_db()  # fails if it was really deleted
    assert entry.deleted_at is not None
    assert "Old thing" not in client.get("/").content.decode()

    html = client.get("/trash/").content.decode()
    assert "Old thing" in html
    assert f"<td>{kind}</td>" in html
    assert "30 days left" in html


def test_entries_in_the_trash_do_not_count_as_progress(client, user):
    user.entries.create(title="a")
    create_deleted(user, title="b", done=True)

    assert "0 of 1 done" in client.get("/").content.decode()


@pytest.mark.parametrize("action", ["edit", "delete", "toggle"])
def test_entries_in_the_trash_cannot_be_changed(client, user, action):
    entry = create_deleted(user, title="old")

    assert client.post(f"/entries/{entry.pk}/{action}/", {"title": "new"}).status_code == 404


# ---------- Restore ----------


def test_restore_puts_the_entry_back_unchanged(client, user):
    due = timezone.now()
    todo = create_deleted(user, title="Dentist", body="Bring card", done=True, due_at=due)

    response = client.post(f"/entries/{todo.pk}/restore/", follow=True)

    assert "Entry restored." in response.content.decode()
    todo.refresh_from_db()
    assert todo.deleted_at is None
    assert (todo.body, todo.done, todo.due_at) == ("Bring card", True, due)
    assert "Dentist" in client.get("/").content.decode()
    assert "Dentist" not in client.get("/trash/").content.decode()


def test_restore_only_works_with_post(client, user):
    entry = create_deleted(user, title="a")

    assert client.get(f"/entries/{entry.pk}/restore/").status_code == 405


# ---------- Delete forever and empty the trash ----------


def test_delete_forever_asks_first(client, user):
    entry = create_deleted(user, title="Old thing")
    create_deleted(user, title="Keep me")
    url = f"/entries/{entry.pk}/delete-forever/"

    assert "This cannot be undone." in client.get(url).content.decode()
    assert Entry.objects.count() == 2  # opening the page deletes nothing

    client.post(url)
    assert Entry.objects.get().title == "Keep me"


def test_only_entries_in_the_trash_can_be_deleted_forever(client, user):
    entry = user.entries.create(title="still in use")

    assert client.post(f"/entries/{entry.pk}/delete-forever/").status_code == 404
    assert Entry.objects.count() == 1


def test_empty_trash_asks_first_and_keeps_other_entries(client, user):
    user.entries.create(title="Keep me")
    create_deleted(user, title="old todo")
    create_deleted(user, title="old note", kind="note")

    assert "Entries in the trash: 2" in client.get("/trash/empty/").content.decode()
    assert Entry.objects.count() == 3

    response = client.post("/trash/empty/", follow=True)
    assert "The trash is empty." in response.content.decode()
    assert Entry.objects.get().title == "Keep me"


# ---------- The 30 days ----------


@pytest.mark.parametrize("page", ["/", "/trash/"])
def test_entries_are_deleted_after_30_days_in_the_trash(client, user, page):
    create_deleted(user, days_ago=29, title="29 days")
    create_deleted(user, days_ago=30, title="30 days")

    client.get(page)

    assert Entry.objects.get().title == "29 days"
    assert "1 day left" in client.get("/trash/").content.decode()


def test_old_entries_that_are_not_in_the_trash_stay(client, user):
    entry = user.entries.create(title="old but in use")
    Entry.objects.filter(pk=entry.pk).update(created_at=timezone.now() - timedelta(days=400))

    client.get("/")

    assert Entry.objects.count() == 1


# ---------- Counter and other users ----------


def test_the_icon_shows_how_many_entries_are_in_the_trash(client, user):
    assert '<span class="icon__badge">0</span>' in client.get("/").content.decode()

    create_deleted(user, title="a")
    create_deleted(user, title="b", kind="note")

    assert '<span class="icon__badge">2</span>' in client.get("/").content.decode()


def test_the_trash_of_other_users_is_private(client, django_user_model):
    other = django_user_model.objects.create_user("aron")
    entry = create_deleted(other, title="secret plan")

    html = client.get("/trash/").content.decode()
    assert "secret plan" not in html
    assert '<span class="icon__badge">0</span>' in html

    assert client.post(f"/entries/{entry.pk}/restore/").status_code == 404
    assert client.post(f"/entries/{entry.pk}/delete-forever/").status_code == 404
    client.post("/trash/empty/")
    entry.refresh_from_db()  # fails if it was deleted
    assert entry.deleted_at is not None
