"""S1: entries are stored in the database."""

import pytest

from entries.models import Entry

pytestmark = pytest.mark.django_db


def test_entry_is_saved_and_read_back(user):
    user.entries.create(title="Buy milk")

    entry = Entry.objects.get(title="Buy milk")
    assert entry.done is False
    assert entry.created_at is not None
    assert str(entry) == "Buy milk"


def test_entries_are_listed_newest_first(user):
    user.entries.create(title="first")
    user.entries.create(title="second")

    assert [e.title for e in Entry.objects.all()] == ["second", "first"]


def test_entry_can_be_added_in_admin(admin_client, user):
    response = admin_client.post(
        "/admin/entries/entry/add/",
        {"owner": user.pk, "kind": "todo", "title": "From admin", "done": "on"},
    )

    assert response.status_code == 302  # redirect = saved
    assert Entry.objects.get(title="From admin").done is True
